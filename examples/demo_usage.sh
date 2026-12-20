#!/usr/bin/env bash
# Примеры запуска утилиты schedule-cli (вариант 7: расписание).
# Запускать из корня проекта: bash examples/demo_usage.sh

set -e  # остановка при первой ошибке

echo "=== 1. Фильтрация по категории (режим process) ==="
python main.py -i data/schedule.json -o data/output.json --mode process --category учёба

echo
echo "=== 2. Комбинированные фильтры + подробный лог ==="
python main.py -i data/schedule.json -o data/output.json --mode process \
    --min-duration 60 --after-date 2026-12-09 -v

echo
echo "=== 3. Поиск пересечений и группировка по дням (режим analyze) ==="
python main.py -i data/schedule.json -o data/analyze.json --mode analyze

echo
echo "=== 4. Статистика по категориям (режим stats) ==="
python main.py -i data/schedule.json -o data/stats.json --mode stats

echo
echo "=== 5. Обработка несуществующего файла (код выхода 1) ==="
python main.py -i data/missing.json -o data/output.json --mode stats || \
    echo "Код выхода: $?"

echo
echo "=== 6. Юнит-тесты ==="
python -m unittest discover -s tests -v
