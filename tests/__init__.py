"""Пакет юнит-тестов утилиты schedule-cli (ЛР 12)."""

import sys
from pathlib import Path

# Позволяет запускать тесты из корня проекта: python -m unittest discover tests -v
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
