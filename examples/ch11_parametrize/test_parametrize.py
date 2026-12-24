"""Пример главы 11 (раздел 11.7): параметризация теста через pytest.

Запуск: pytest -q test_parametrize.py   (нужен pytest; без него этот файл не запустится)
"""

import sys
from pathlib import Path

import pytest

# модуль History лежит в соседней папке примера главы 4
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch04_history"))

from history import Conversion, History  # noqa: E402


@pytest.mark.parametrize("count, expected_len", [
    (0, 0),
    (1, 1),
    (5, 5),
    (7, 5),   # лишние записи вытесняются
])
def test_history_length(count, expected_len):
    h = History(limit=5)
    for n in range(count):
        h.add(Conversion(value=n, source="m", target="m", result=n))
    assert len(h) == expected_len
