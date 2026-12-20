"""Класс-конвейер последовательной обработки событий (ЛР 8).

Конвейер применяет фильтры-замыкания по порядку: выход предыдущего
шага становится входом следующего.
"""

import logging

from ..analyzers.schedule import Schedule

logger = logging.getLogger(__name__)


def create_pipeline(*filters):
    """Фабрика конвейера: собирает несколько фильтров в одну функцию.

    Args:
        filters: произвольное число фильтров вида events -> events.

    Returns:
        Callable[[list[dict]], list[dict]]: функция, применяющая
        все фильтры по порядку слева направо.
    """
    logger.debug("Создан конвейер из %d шагов", len(filters))

    def pipeline(events):
        data = list(events)
        for step in filters:
            data = step(data)
        return data

    return pipeline


class PipelineProcessor:
    """Конвейер обработки: загрузка -> фильтрация -> сортировка -> сохранение.

    Attributes:
        schedule: исходный объект Schedule.
        filters: список фильтров-замыканий.
    """

    def __init__(self, schedule, filters=()):
        """Инициализирует конвейер.

        Args:
            schedule: объект Schedule с исходными данными.
            filters: начальный список фильтров.
        """
        if not isinstance(schedule, Schedule):
            raise TypeError("Ожидался объект Schedule")
        self.schedule = schedule
        self.filters = list(filters)
        logger.info("PipelineProcessor создан: %d событий, %d фильтров",
                    len(self.schedule), len(self.filters))

    def add_filter(self, filter_func):
        """Добавляет фильтр в конец конвейера."""
        self.filters.append(filter_func)
        logger.debug("В конвейер добавлен фильтр %s",
                     getattr(filter_func, "__name__", repr(filter_func)))

    def run(self):
        """Выполняет конвейер: фильтрация, затем сортировка по дате/времени.

        Returns:
            Schedule: отфильтрованное и отсортированное расписание.
        """
        events = list(self.schedule)
        logger.debug("Конвейер запущен: %d событий на входе", len(events))
        for step in self.filters:
            events = step(events)
        result = Schedule.from_events_list(events).sort_by_date_time()
        logger.info("Конвейер завершён: %d событий на выходе", len(result))
        return result
