"""Класс-анализатор расписания (ЛР 7 — ООП и магические методы,
ЛР 9 — альтернативные конструкторы через @classmethod)."""

import json
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

REQUIRED_FIELDS = ("title", "date", "time", "duration", "category")


class ScheduleValidationError(ValueError):
    """Ошибка валидации данных расписания (недостающие поля, формат и т.п.)."""


class Schedule:
    """Хранилище событий с фильтрацией, поиском пересечений и статистикой.

    Событие — словарь с полями:
        title (str): название события;
        date (str): дата в формате 'YYYY-MM-DD';
        time (str): время начала в формате 'HH:MM';
        duration (int|float): длительность в минутах (> 0);
        category (str): категория события.
    """

    def __init__(self, events=None):
        """Создаёт расписание и валидирует каждое событие.

        Args:
            events: итерируемый объект событий (list[dict]) или None.

        Raises:
            ScheduleValidationError: если событие не прошло валидацию.
        """
        self._events = []
        for event in (events or []):
            self._validate(event)
            self._events.append(dict(event))
        logger.info("Schedule создан: %d событий", len(self._events))

    # ------------------------- Валидация -------------------------
    @staticmethod
    def _validate(event):
        """Проверяет структуру и типы полей одного события.

        Raises:
            ScheduleValidationError: при любом нарушении формата.
        """
        if not isinstance(event, dict):
            raise ScheduleValidationError(
                f"Событие не является словарём: {event!r}")
        missing = [field for field in REQUIRED_FIELDS if field not in event]
        if missing:
            raise ScheduleValidationError(
                f"В событии отсутствуют поля: {', '.join(missing)}")
        try:
            datetime.strptime(str(event["date"]), "%Y-%m-%d")
            datetime.strptime(str(event["time"]), "%H:%M")
        except ValueError as exc:
            raise ScheduleValidationError(
                f"Неверный формат даты/времени у события "
                f"{event.get('title')!r}: {exc}") from exc
        if not isinstance(event["duration"], (int, float)) or event["duration"] <= 0:
            raise ScheduleValidationError(
                f"Длительность должна быть положительным числом "
                f"у события {event.get('title')!r}")
        if not str(event["title"]).strip():
            raise ScheduleValidationError("Пустое название события")
        if not str(event["category"]).strip():
            raise ScheduleValidationError("Пустая категория события")

    # ------------------- Конструкторы (ЛР 9) ---------------------
    @classmethod
    def from_json(cls, path):
        """Альтернативный конструктор: загружает расписание из JSON-файла.

        Args:
            path: путь к файлу (str или pathlib.Path).

        Returns:
            Schedule: новый объект расписания.

        Raises:
            FileNotFoundError: файл не существует.
            ScheduleValidationError: файл не является корректным JSON
                или содержит не список событий.
        """
        file_path = Path(path)
        logger.debug("Загрузка расписания из %s", file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Входной файл не найден: {file_path}")
        try:
            with file_path.open("r", encoding="utf-8") as fh:
                raw = json.load(fh)
        except json.JSONDecodeError as exc:
            raise ScheduleValidationError(
                f"Файл {file_path} не является корректным JSON: {exc}") from exc
        return cls.from_events_list(raw)

    @classmethod
    def from_events_list(cls, events):
        """Альтернативный конструктор: создаёт расписание из списка событий.

        Args:
            events: список словарей-событий.

        Returns:
            Schedule: новый объект расписания.

        Raises:
            ScheduleValidationError: если на вход пришёл не список.
        """
        if not isinstance(events, list):
            raise ScheduleValidationError(
                f"Ожидался список событий (list[dict]), получено {type(events).__name__}")
        logger.debug("from_events_list: %d событий на входе", len(events))
        return cls(events)

    # ------------------- Магические методы (ЛР 7) ----------------
    def __len__(self):
        """Число событий в расписании."""
        return len(self._events)

    def __str__(self):
        """Человекочитаемое представление расписания."""
        if not self._events:
            return "Schedule: событий нет"
        lines = [f"Schedule: {len(self._events)} событий(я)"]
        for index, event in enumerate(self._events, start=1):
            lines.append(
                f"  {index}. [{event['date']} {event['time']}] "
                f"{event['title']} ({event['category']}, {event['duration']} мин)")
        if len(self._events) > 5:
            lines.append(f"  ... и ещё {len(self._events) - 5}")
        return "\n".join(lines)

    def __call__(self, category=None):
        """Вызов объекта как функции: возвращает события расписания.

        Args:
            category: если задана — вернуть только события этой категории.

        Returns:
            list[dict]: копия списка событий.
        """
        events = list(self._events)
        if category is not None:
            target = str(category).strip().lower()
            events = [e for e in events
                      if str(e["category"]).strip().lower() == target]
        logger.debug("__call__ по категории %r: %d событий", category, len(events))
        return events

    def __iter__(self):
        """Итерация по событиям расписания."""
        return iter(self._events)

    # ------------------- Основная логика -------------------------
    @staticmethod
    def _to_minutes(time_str):
        """Переводит 'HH:MM' в количество минут с начала суток."""
        hours, minutes = str(time_str).split(":")
        return int(hours) * 60 + int(minutes)

    def _start_minutes(self, event):
        """Начало события в минутах с начала суток."""
        return self._to_minutes(event["time"])

    def _overlap(self, first, second):
        """Проверяет, пересекаются ли два события по времени."""
        a_start = self._start_minutes(first)
        a_end = a_start + first["duration"]
        b_start = self._start_minutes(second)
        b_end = b_start + second["duration"]
        return a_start < b_end and b_start < a_end

    def filter_events(self, predicate):
        """Возвращает новый Schedule с событиями, удовлетворяющими предикату.

        Args:
            predicate: функция вида event -> bool.
        """
        selected = [event for event in self._events if predicate(event)]
        logger.debug("filter_events: осталось %d из %d", len(selected), len(self._events))
        return self.from_events_list(selected)

    def sort_by_date_time(self):
        """Возвращает новый Schedule с событиями, отсортированными по дате и времени."""
        ordered = sorted(
            self._events,
            key=lambda e: (str(e["date"]), self._to_minutes(e["time"])))
        logger.debug("Сортировка по дате и времени выполнена")
        return self.from_events_list(ordered)

    def find_conflicts(self):
        """Находит пересекающиеся по времени события в рамках одного дня.

        Returns:
            list[tuple[dict, dict]]: пары пересекающихся событий.
        """
        conflicts = []
        for _day, events in sorted(self.group_by_day().items()):
            ordered = sorted(events, key=lambda e: self._start_minutes(e))
            for i in range(len(ordered)):
                for j in range(i + 1, len(ordered)):
                    if self._overlap(ordered[i], ordered[j]):
                        conflicts.append((ordered[i], ordered[j]))
        logger.info("Поиск пересечений: найдено %d пар", len(conflicts))
        return conflicts

    def group_by_day(self):
        """Группирует события по датам (внутри дня — по времени начала).

        Returns:
            dict[str, list[dict]]: дата -> отсортированный список событий.
        """
        groups = {}
        for event in self._events:
            groups.setdefault(str(event["date"]), []).append(event)
        for events in groups.values():
            events.sort(key=lambda e: self._start_minutes(e))
        result = dict(sorted(groups.items()))
        logger.debug("Группировка по дням: %d дней", len(result))
        return result

    def time_by_category(self):
        """Суммарное время событий по категориям.

        Returns:
            dict[str, float]: категория -> суммарные минуты (по убыванию).
        """
        result = {}
        for event in self._events:
            result[event["category"]] = (
                result.get(event["category"], 0) + event["duration"])
        ordered = dict(sorted(result.items(), key=lambda kv: -kv[1]))
        logger.debug("Суммарное время по категориям: %s", ordered)
        return ordered

    def total_minutes(self):
        """Суммарная длительность всех событий в минутах."""
        return sum(event["duration"] for event in self._events)

    def to_list(self):
        """Возвращает копию списка событий (для сохранения в JSON)."""
        return [dict(event) for event in self._events]

    def to_json_file(self, path):
        """Сохраняет события расписания в JSON-файл.

        Args:
            path: путь к выходному файлу (str или pathlib.Path).
        """
        file_path = Path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as fh:
            json.dump(self.to_list(), fh, ensure_ascii=False, indent=2)
        logger.info("Результат сохранён: %s (%d событий)", file_path, len(self._events))
