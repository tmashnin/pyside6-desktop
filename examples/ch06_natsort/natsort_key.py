"""Пример главы 6 (раздел 6.5): ключ сортировки, который понимает числа внутри строки."""

import re


def natural_key(text: str) -> list:
    """'файл10' -> ['файл', 10, '']; числа сравниваются как числа, а не как текст."""
    parts = re.split(r"(\d+)", text.casefold())
    return [int(p) if p.isdigit() else p for p in parts]
