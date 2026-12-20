"""schedcli — консольная утилита управления расписанием (вариант 7).

Пакет содержит фабрики-замыкания, декораторы, класс-анализатор
расписания с @classmethod и класс-конвейер обработки данных.
"""

from .analyzers.schedule import Schedule, ScheduleValidationError
from .factories.filters import (
    create_category_filter,
    create_date_filter,
    create_duration_filter,
)
from .pipeline.processor import PipelineProcessor, create_pipeline
from .decorators.tools import count_calls, log_calls, measure_time

__all__ = [
    "Schedule",
    "ScheduleValidationError",
    "create_category_filter",
    "create_date_filter",
    "create_duration_filter",
    "create_pipeline",
    "PipelineProcessor",
    "log_calls",
    "count_calls",
    "measure_time",
]

__version__ = "1.0.0"
