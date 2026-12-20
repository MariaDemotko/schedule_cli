"""Тесты фабрики конвейера и класса PipelineProcessor (ЛР 8)."""


"""Позволяет запускать тесты из корня проекта: python -m unittest discover -s tests -v"""

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import unittest

from schedcli.analyzers.schedule import Schedule
from schedcli.factories.filters import (
    create_category_filter,
    create_date_filter,
    create_duration_filter,
)
from schedcli.pipeline.processor import PipelineProcessor, create_pipeline


def sample_events():
    """Фикстура: пять событий."""
    return [
        {"title": "Лекция", "date": "2026-12-08", "time": "10:00", "duration": 90, "category": "учёба"},
        {"title": "Консультация", "date": "2026-12-08", "time": "11:00", "duration": 45, "category": "учёба"},
        {"title": "Тренировка", "date": "2026-12-08", "time": "18:00", "duration": 60, "category": "спорт"},
        {"title": "Встреча", "date": "2026-12-09", "time": "14:00", "duration": 30, "category": "работа"},
        {"title": "Прогулка", "date": "2026-12-10", "time": "09:00", "duration": 60, "category": "спорт"},
    ]


class TestCreatePipeline(unittest.TestCase):
    """Тесты фабрики create_pipeline."""

    def test_applies_filters_in_order(self):
        """Конвейер применяет фильтры по порядку (уменьшение набора)."""
        pipeline = create_pipeline(
            create_category_filter("учёба"),
            create_duration_filter(60),
        )
        result = pipeline(sample_events())
        self.assertEqual([e["title"] for e in result], ["Лекция"])

    def test_no_filters_returns_all(self):
        """Конвейер без фильтров возвращает вход без изменений."""
        self.assertEqual(create_pipeline()(sample_events()), sample_events())

    def test_empty_input(self):
        """На пустом входе конвейер возвращает пустой список (граничный случай)."""
        pipeline = create_pipeline(create_category_filter("спорт"))
        self.assertEqual(pipeline([]), [])


class TestPipelineProcessor(unittest.TestCase):
    """Тесты класса-конвейера PipelineProcessor."""

    def test_run_filters_and_sorts(self):
        """run() фильтрует и сортирует события по дате и времени."""
        schedule = Schedule.from_events_list(sample_events())
        processor = PipelineProcessor(schedule)
        processor.add_filter(create_date_filter("2026-12-09"))
        result = processor.run()
        titles = [e["title"] for e in result]
        self.assertEqual(titles, ["Встреча", "Прогулка"])

    def test_run_without_filters(self):
        """run() без фильтров возвращает все события, отсортированные."""
        result = PipelineProcessor(Schedule.from_events_list(sample_events())).run()
        self.assertEqual(len(result), 5)
        titles = [e["title"] for e in result]
        self.assertEqual(titles[0], "Лекция")  # самое раннее событие
        self.assertEqual(len(result.find_conflicts()), 1)  # Лекция и Консультация

    def test_processor_rejects_wrong_type(self):
        """Конвейер требует объект Schedule (граничный случай)."""
        with self.assertRaises(TypeError):
            PipelineProcessor([{"title": "x"}])

    def test_processor_with_initial_filters(self):
        """Фильтры можно передать сразу в конструктор."""
        schedule = Schedule.from_events_list(sample_events())
        processor = PipelineProcessor(
            schedule, filters=[create_category_filter("спорт")])
        result = processor.run()
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()
