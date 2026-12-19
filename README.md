# schedule-cli — Система управления расписанием

> Итоговый проект по курсу «Программирование на Python» (вариант 7)

Консольная утилита для управления учебным/рабочим расписанием:
фильтрация событий по категории, дате и длительности, поиск пересечений,
группировка по дням и статистика по категориям.

**Автор:** [Фамилия Имя] · **Группа:** [номер группы] · **Версия:** 1.0.0

## Возможности

- 3 режима работы: `process` (фильтрация и сортировка), `analyze` (пересечения и дни), `stats` (статистика);
- 3 фабрики-замыкания: по категории, по дате, по минимальной длительности;
- класс-конвейер `PipelineProcessor` и фабрика `create_pipeline`;
- класс `Schedule` с магическими методами (`__len__`, `__str__`, `__call__`, `__iter__`)
  и двумя альтернативными конструкторами (`from_json`, `from_events_list`);
- декораторы `@log_calls`, `@count_calls` (ЛР 8) и новый `@measure_time`;
- логирование в консоль и `data/app.log` (уровни DEBUG/INFO/ERROR);
- юнит-тесты (39 тестов, unittest) и профилирование (cProfile, timeit).

## Структура проекта

```
schedule-cli/
├── README.md              # этот файл
├── REPORT.md              # отчёт по проекту
├── LICENSE                # MIT
├── requirements.txt       # зависимости
├── .gitignore             # исключения Git
├── main.py                # точка входа — CLI
├── data/
│   ├── schedule.json      # пример входных данных (коммитится)
│   ├── app.log            # журнал (в .gitignore)
│   └── output.json        # результат (в .gitignore)
├── src/
│   └── schedcli/
│       ├── __init__.py    # реэкспорт + __version__
│       ├── logger.py      # настройка логирования (ЛР 11)
│       ├── factories/
│       │   ├── __init__.py
│       │   └── filters.py         # фабрики-замыкания (ЛР 8)
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py           # декораторы (ЛР 8)
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── schedule.py        # класс Schedule (ЛР 7, 9)
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py       # класс-конвейер (ЛР 8)
├── tests/
│   ├── __init__.py
│   ├── test_factories.py  # тесты фабрик и декораторов
│   ├── test_analyzers.py  # тесты класса Schedule
│   └── test_pipeline.py   # тесты конвейера
└── examples/
    └── demo_usage.sh      # примеры запуска
```

## Формат входного файла

Входной файл — JSON со списком событий:

```json
[
  {
    "title": "Лекция по программированию",
    "date": "2026-12-08",
    "time": "10:00",
    "duration": 90,
    "category": "учёба"
  }
]
```

| Поле | Тип | Описание |
|---|---|---|
| `title` | str | непустое название события |
| `date` | str | дата в формате `YYYY-MM-DD` |
| `time` | str | время начала в формате `HH:MM` |
| `duration` | int > 0 | длительность в минутах |
| `category` | str | непустая категория (`учёба`, `работа`, `спорт`…) |

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | str (обяз.) | путь к входному JSON-файлу |
| `--output` | `-o` | str (обяз.) | путь к выходному JSON-файлу |
| `--mode` | `-m` | choice (обяз.) | режим: `process` / `analyze` / `stats` |
| `--verbose` | `-v` | флаг | уровень логирования DEBUG вместо INFO |
| `--category` | — | str | фильтр по категории (режим `process`) |
| `--after-date` | — | str | события с датой не раньше (режим `process`) |
| `--min-duration` | — | int | события длительностью не менее N минут (режим `process`) |

Коды выхода: `0` — успех; `1` — входной файл не найден / ошибка ввода-вывода;
`2` — некорректный формат данных; `3` — прочая ошибка.

## Примеры запуска

```bash
# Отфильтровать учёбу и сохранить в data/output.json
python main.py -i data/schedule.json -o data/output.json --mode process --category учёба

# Отфильтровать длительные события не раньше 9 декабря, с подробным логом
python main.py -i data/schedule.json -o data/output.json --mode process --min-duration 60 --after-date 2026-12-09 -v

# Найти пересечения событий и сгруппировать по дням
python main.py -i data/schedule.json -o data/analyze.json --mode analyze

# Статистика времени по категориям
python main.py -i data/schedule.json -o data/stats.json --mode stats
```

## Тесты и профилирование

```bash
# Запуск юнит-тестов
python -m unittest discover -s tests -v

# Покрытие кода
coverage run -m unittest discover -s tests
coverage report -m

# Профилирование cProfile
python -m cProfile -s cumulative main.py -i data/schedule.json -o data/output.json --mode process

# Профилирование timeit (см. examples/demo_usage.sh)
python -m timeit -n 1000 -s "import sys; sys.path.insert(0, 'src'); from schedcli.factories.filters import create_category_filter; events = [{'title': 'x', 'date': '2026-12-08', 'time': '10:00', 'duration': 30, 'category': 'учёба'}] * 50" "create_category_filter('учёба')(events)"
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
