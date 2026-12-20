"""Фабрики-замыкания для фильтрации событий расписания (ЛР 8).

Каждая функция-фабрика принимает параметры фильтра и возвращает
замыкание вида ``filter(events) -> list[dict]``. Замыкание "запоминает"
свои параметры и может использоваться независимо, в том числе
внутри конвейера (см. schedcli.pipeline).
"""

import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def _parse_date(value):
    """Преобразует строку 'YYYY-MM-DD' в объект date.

    Raises:
        ValueError: если строка не соответствует формату даты.
    """
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def create_date_filter(after_date):
    """Фабрика фильтра по дате.

    Args:
        after_date: дата формата 'YYYY-MM-DD'; остаются события,
            у которых дата не раньше указанной.

    Returns:
        Callable[[list[dict]], list[dict]]: замыкание-фильтр.
    """
    threshold = _parse_date(after_date)
    logger.debug("Создан фильтр по дате: after_date=%s", after_date)

    def date_filter(events):
        result = [
            event for event in events
            if _parse_date(event["date"]) >= threshold
        ]
        logger.debug("[date_filter] было %d событий, осталось %d",
                     len(events), len(result))
        return result

    return date_filter


def create_category_filter(category):
    """Фабрика фильтра по категории (сравнение без учёта регистра).

    Args:
        category: название категории (например, 'учёба').

    Returns:
        Callable[[list[dict]], list[dict]]: замыкание-фильтр.
    """
    target = str(category).strip().lower()
    logger.debug("Создан фильтр по категории: %s", category)

    def category_filter(events):
        result = [
            event for event in events
            if str(event["category"]).strip().lower() == target
        ]
        logger.debug("[category_filter] '%s': было %d, осталось %d",
                     category, len(events), len(result))
        return result

    return category_filter


def create_duration_filter(min_duration):
    """Фабрика фильтра по минимальной длительности.

    Args:
        min_duration: минимальная длительность события в минутах.

    Returns:
        Callable[[list[dict]], list[dict]]: замыкание-фильтр.
    """
    min_duration = int(min_duration)
    logger.debug("Создан фильтр по длительности: min=%d мин", min_duration)

    def duration_filter(events):
        result = [
            event for event in events
            if event["duration"] >= min_duration
        ]
        logger.debug("[duration_filter] мин %d мин: было %d, осталось %d",
                     min_duration, len(events), len(result))
        return result

    return duration_filter
