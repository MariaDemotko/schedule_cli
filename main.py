"""CLI-интерфейс утилиты schedule-cli (вариант 7: расписание).

Точка входа: разбор аргументов, запуск нужного режима, обработка
ошибок и коды выхода (0 — успех, 1 — файл не найден, 2 — некорректный
формат данных, 3 — прочая ошибка).

Пример:
    python main.py -i data/schedule.json -o data/output.json \
        --mode process --category учёба -v
"""

import argparse
import json
import logging
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from schedcli.analyzers.schedule import Schedule, ScheduleValidationError  # noqa: E402
from schedcli.factories.filters import (  # noqa: E402
    create_category_filter,
    create_date_filter,
    create_duration_filter,
)
from schedcli.pipeline.processor import PipelineProcessor  # noqa: E402
from schedcli.logger import setup_logging  # noqa: E402

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_FORMAT_ERROR = 2
EXIT_UNEXPECTED = 3

LOG_FILE = Path(__file__).resolve().parent / "data" / "app.log"


def parse_args(argv=None):
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="schedule-cli",
        description="Консольная утилита управления расписанием: "
                    "фильтрация событий, поиск пересечений и статистика.",
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному JSON-файлу с расписанием")
    parser.add_argument("-o", "--output", required=True,
                        help="путь к выходному JSON-файлу с результатом")
    parser.add_argument("-m", "--mode", required=True,
                        choices=["process", "analyze", "stats"],
                        help="режим работы утилиты")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод (уровень логирования DEBUG)")
    parser.add_argument("--category", default=None,
                        help="[process] фильтр по категории событий")
    parser.add_argument("--after-date", default=None,
                        help="[process] оставить события с датой не раньше (YYYY-MM-DD)")
    parser.add_argument("--min-duration", type=int, default=None,
                        help="[process] оставить события длительностью не менее N минут")
    return parser.parse_args(argv)


def build_filters(args):
    """Собирает список фильтров из аргументов CLI (в порядке применения)."""
    filters = []
    if args.category is not None:
        filters.append(create_category_filter(args.category))
    if args.after_date is not None:
        filters.append(create_date_filter(args.after_date))
    if args.min_duration is not None:
        filters.append(create_duration_filter(args.min_duration))
    return filters


def run_process(args, log):
    """Режим process: фильтрация + сортировка + сохранение результата."""
    schedule = Schedule.from_json(args.input)
    processor = PipelineProcessor(schedule)
    for filter_func in build_filters(args):
        processor.add_filter(filter_func)
    result = processor.run()
    result.to_json_file(args.output)
    print(f"Режим process: осталось {len(result)} из {len(schedule)} событий.")
    print(str(result))
    print(f"Результат сохранён в {args.output}")


def run_analyze(args, log):
    """Режим analyze: пересечения событий и группировка по дням."""
    schedule = Schedule.from_json(args.input)
    conflicts = schedule.find_conflicts()
    days = schedule.group_by_day()

    print(f"Режим analyze: всего событий {len(schedule)}.")
    if conflicts:
        print(f"Найдено пересечений: {len(conflicts)}")
        for first, second in conflicts:
            print(f"  ! {first['title']} ({first['time']}, {first['duration']} мин) "
                  f"и {second['title']} ({second['time']}, {second['duration']} мин) "
                  f"— {first['date']}")
    else:
        print("Пересечений не найдено.")

    print("События по дням:")
    for day, events in days.items():
        titles = ", ".join(e["title"] for e in events)
        print(f"  {day}: {titles}")

    report = {
        "total_events": len(schedule),
        "conflicts": [
            [dict(first), dict(second)] for first, second in conflicts
        ],
        "days": days,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with Path(args.output).open("w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    log.info("Отчёт analyze сохранён: %s", args.output)
    print(f"Отчёт сохранён в {args.output}")


def run_stats(args, log):
    """Режим stats: статистика по категориям и общие показатели."""
    schedule = Schedule.from_json(args.input)
    by_category = schedule.time_by_category()
    total = schedule.total_minutes()
    average = total / len(schedule) if len(schedule) else 0.0

    print(f"Режим stats: всего событий {len(schedule)}.")
    print("Суммарное время по категориям:")
    for category, minutes in by_category.items():
        print(f"  {category}: {minutes:g} мин")
    print(f"Общее время: {total:g} мин, средняя длительность события: {average:g} мин")

    report = {
        "total_events": len(schedule),
        "total_minutes": total,
        "average_minutes": average,
        "time_by_category": by_category,
    }
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with Path(args.output).open("w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    log.info("Отчёт stats сохранён: %s", args.output)
    print(f"Отчёт сохранён в {args.output}")


def main(argv=None):
    """Точка входа: настраивает логирование и запускает выбранный режим."""
    args = parse_args(argv)
    log = setup_logging(verbose=args.verbose, log_file=LOG_FILE)
    log = logging.getLogger("schedcli.main")
    log.debug("Аргументы запуска: %s", vars(args))
    log.info("Запуск утилиты: режим %s", args.mode)

    runners = {
        "process": run_process,
        "analyze": run_analyze,
        "stats": run_stats,
    }
    try:
        runners[args.mode](args, log)
        log.info("Завершено успешно (код выхода 0)")
        return EXIT_OK
    except FileNotFoundError as exc:
        log.error(str(exc))
        return EXIT_INPUT_ERROR
    except (ScheduleValidationError, json.JSONDecodeError) as exc:
        log.error("Ошибка формата данных: %s", exc)
        return EXIT_FORMAT_ERROR
    except OSError as exc:
        log.error("Ошибка ввода-вывода: %s", exc)
        return EXIT_INPUT_ERROR
    except Exception as exc:  # noqa: BLE001
        log.error("Непредвиденная ошибка: %s", exc)
        return EXIT_UNEXPECTED


if __name__ == "__main__":
    sys.exit(main())
