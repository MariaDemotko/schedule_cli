"""Настройка логирования утилиты (ЛР 11).

Функция setup_logging() настраивает одновременный вывод:
- в консоль (уровень DEBUG при --verbose, иначе INFO);
- в файл data/app.log в режиме добавления ("a"), всегда DEBUG.
"""

import logging
import sys
from pathlib import Path

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(verbose=False, log_file=None):
    """Настраивает логгер пакета schedcli и возвращает его.

    Args:
        verbose: если True — консольный уровень DEBUG, иначе INFO.
        log_file: путь к файлу журнала; None — писать только в консоль.

    Returns:
        logging.Logger: корневой логгер пакета.
    """
    logger = logging.getLogger("schedcli")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(formatter)
    logger.addHandler(console)

    if log_file is not None:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.debug("Логирование настроено: verbose=%s, файл=%s", verbose, log_file)
    return logger
