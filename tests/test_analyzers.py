"""Тесты класса Schedule: конструкторы, магические методы, анализ."""

import json
import tempfile

"""Позволяет запускать тесты из корня проекта: python -m unittest discover -s tests -v"""

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import unittest
from pathlib import Path

from schedcli.analyzers.schedule import Schedule, ScheduleValidationError


def sample_events():
    """Фикстура: события с одним пересечением."""
    return [
        {"title": "Лекция", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
        {"title": "Консультация", "date": "2026-12-08", "time": "11:00", "duration": 45, "category": "учёба"},
        {"title": "Тренировка", "date": "2026-12-08", "time": "18:00", "duration": 60, "category": "спорт"},
        {"title": "Встреча", "date": "2026-12-09", "time": "14:00", "duration": 45, "category": "работа"},
    ]


class TestConstructors(unittest.TestCase):
    """Тесты конструкторов и валидации (ЛР 9)."""

    def test_from_events_list(self):
        """from_events_list создаёт объект с нужным числом событий."""
        self.assertEqual(len(Schedule.from_events_list(sample_events())), 4)

    def test_from_events_list_not_a_list(self):
        """Словарь вместо списка вызывает ошибку валидации."""
        with self.assertRaises(ScheduleValidationError):
            Schedule.from_events_list({"title": "x"})

    def test_from_json(self):
        """from_json читает корректный файл."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "schedule.json"
            path.write_text(json.dumps(sample_events(), ensure_ascii=False),
                            encoding="utf-8")
            self.assertEqual(len(Schedule.from_json(path)), 4)

    def test_from_json_missing_file(self):
        """Несуществующий файл вызывает FileNotFoundError (граничный случай)."""
        with self.assertRaises(FileNotFoundError):
            Schedule.from_json("no_such_file.json")

    def test_from_json_invalid_json(self):
        """Битый JSON вызывает ScheduleValidationError (граничный случай)."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.json"
            path.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ScheduleValidationError):
                Schedule.from_json(path)

    def test_from_json_not_a_list(self):
        """JSON не-список вызывает ScheduleValidationError (граничный случай)."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "not_list.json"
            path.write_text('{"a": 1}', encoding="utf-8")
            with self.assertRaises(ScheduleValidationError):
                Schedule.from_json(path)

    def test_invalid_event_raises(self):
        """Событие без поля duration отклоняется."""
        bad = {"title": "x", "date": "2026-12-08", "time": "10:00", "category": "учёба"}
        with self.assertRaises(ScheduleValidationError):
            Schedule.from_events_list([bad])


class TestMagicMethods(unittest.TestCase):
    """Тесты магических методов (ЛР 7)."""

    def test_len(self):
        """__len__ возвращает число событий."""
        self.assertEqual(len(Schedule.from_events_list(sample_events())), 4)

    def test_len_empty(self):
        """Пустое расписание имеет длину 0 (граничный случай)."""
        self.assertEqual(len(Schedule()), 0)

    def test_str_contains_events(self):
        """__str__ содержит количество и названия событий."""
        text = str(Schedule.from_events_list(sample_events()))
        self.assertIn("4 событий", text)
        self.assertIn("Лекция", text)

    def test_str_empty(self):
        """__str__ пустого расписания сообщает об отсутствии событий."""
        self.assertIn("событий нет", str(Schedule()))

    def test_call_filters_by_category(self):
        """__call__ без аргумента возвращает всё, с категорией — только её события."""
        schedule = Schedule.from_events_list(sample_events())
        self.assertEqual(len(schedule()), 4)
        self.assertEqual(len(schedule("учёба")), 2)

    def test_iter(self):
        """__iter__ позволяет перебирать события в цикле."""
        titles = [e["title"] for e in Schedule.from_events_list(sample_events())]
        self.assertEqual(titles, ["Лекция", "Консультация", "Тренировка", "Встреча"])


class TestAnalysis(unittest.TestCase):
    """Тесты логики анализа расписания."""

    def setUp(self):
        """Создаёт расписание-фикстуру."""
        self.schedule = Schedule.from_events_list(sample_events())

    def test_find_conflicts(self):
        """Пересечение Лекция (10:00-11:30) и Консультация (11:00-11:45) найдено."""
        conflicts = self.schedule.find_conflicts()
        self.assertEqual(len(conflicts), 1)
        pair_titles = {conflicts[0][0]["title"], conflicts[0][1]["title"]}
        self.assertEqual(pair_titles, {"Лекция", "Консультация"})

    def test_find_conflicts_empty(self):
        """Без пересечений список пуст (граничный случай)."""
        events = [
            {"title": "A", "date": "2026-12-08", "time": "10:00", "duration": 60, "category": "x"},
            {"title": "B", "date": "2026-12-08", "time": "11:00", "duration": 60, "category": "x"},
        ]
        self.assertEqual(Schedule.from_events_list(events).find_conflicts(), [])

    def test_group_by_day(self):
        """Группировка по дням: 3 события 2026-12-08, 1 — 2026-12-09."""
        days = self.schedule.group_by_day()
        self.assertEqual(list(days.keys()), ["2026-12-08", "2026-12-09"])
        self.assertEqual(len(days["2026-12-08"]), 3)

    def test_group_by_day_sorted_by_time(self):
        """Внутри дня события отсортированы по времени."""
        events = self.schedule.group_by_day()["2026-12-08"]
        times = [e["time"] for e in events]
        self.assertEqual(times, ["10:00", "11:00", "18:00"])

    def test_time_by_category(self):
        """Суммарное время по категориям считается верно."""
        result = self.schedule.time_by_category()
        self.assertEqual(result, {"учёба": 135, "спорт": 60, "работа": 45})

    def test_sort_by_date_time(self):
        """Сортировка располагает события по дате и времени."""
        shuffled = [
            {"title": "Позднее", "date": "2026-12-09", "time": "15:00", "duration": 30, "category": "x"},
            {"title": "Раннее", "date": "2026-12-08", "time": "09:00", "duration": 30, "category": "x"},
        ]
        ordered = Schedule.from_events_list(shuffled).sort_by_date_time()
        titles = [e["title"] for e in ordered]
        self.assertEqual(titles, ["Раннее", "Позднее"])

    def test_total_minutes(self):
        """Суммарная длительность всех событий."""
        self.assertEqual(self.schedule.total_minutes(), 240)

    def test_to_json_file_roundtrip(self):
        """Сохранение и повторная загрузка дают тот же список событий."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.json"
            self.schedule.to_json_file(path)
            reloaded = Schedule.from_json(path)
            self.assertEqual(reloaded.to_list(), self.schedule.to_list())


if __name__ == "__main__":
    unittest.main()
