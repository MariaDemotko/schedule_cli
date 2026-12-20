"""Декораторы утилиты (ЛР 8 и новый декоратор времени).

Содержит:
- @log_calls — логирует каждый вызов декорируемой функции;
- @count_calls — считает количество вызовов (атрибут ``calls``, сброс ``reset()``);
- @measure_time — НОВЫЙ декоратор (отличается от ЛР 8): измеряет и
  накапливает время выполнения функции (``last_time``, ``total_time``).

Все декораторы сохраняют метаданные функции через functools.wraps.
"""

import functools
import logging
import time

logger = logging.getLogger(__name__)


def log_calls(func):
    """Декоратор: логирует вызовы функции и её результат на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug("[log_calls] вызов %s(args=%r, kwargs=%r)",
                     func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("[log_calls] %s вернула %r", func.__name__, result)
        return result

    return wrapper


def count_calls(func):
    """Декоратор: считает число вызовов функции."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.calls += 1
        logger.debug("[count_calls] %s вызывана %d раз(а)",
                     func.__name__, wrapper.calls)
        return func(*args, **kwargs)

    wrapper.calls = 0

    def reset():
        """Сбрасывает счётчик вызовов."""
        wrapper.calls = 0

    wrapper.reset = reset
    return wrapper


def measure_time(func):
    """НОВЫЙ декоратор: измеряет время выполнения функции.

    После каждого вызова обновляет атрибуты обёртки:
    ``last_time`` — время последнего вызова (сек),
    ``total_time`` — суммарное время всех вызовов (сек).
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        wrapper.last_time = elapsed
        wrapper.total_time += elapsed
        logger.info("[measure_time] %s: %.6f с (всего %.6f с)",
                    func.__name__, elapsed, wrapper.total_time)
        return result

    wrapper.last_time = 0.0
    wrapper.total_time = 0.0
    return wrapper
