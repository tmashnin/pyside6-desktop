"""Пример главы 9 (раздел 9.15): безопасные названия листов Excel и отчёт по месяцам."""

import re

from openpyxl import Workbook

_FORBIDDEN = re.compile(r"[\\/*?:\[\]]")
MAX_LEN = 31


def safe_sheet_title(title: str, used: set[str]) -> str:
    """Убирает запрещённые символы, обрезает до 31 знака и делает название уникальным."""
    base = _FORBIDDEN.sub("_", title).strip() or "Лист"
    base = base[:MAX_LEN]
    candidate, n = base, 2
    while candidate.casefold() in {u.casefold() for u in used}:
        suffix = f" ({n})"
        candidate = base[: MAX_LEN - len(suffix)] + suffix
        n += 1
    used.add(candidate)
    return candidate


def write_by_month(path, rows_by_month: dict[str, list[list]]):
    wb = Workbook()
    wb.remove(wb.active)
    used: set[str] = set()
    for month, rows in rows_by_month.items():
        ws = wb.create_sheet(title=safe_sheet_title(month, used))
        ws.append(["Дата", "Товар", "Количество", "Цена", "Сумма"])
        for row in rows:
            ws.append(row)
    wb.save(path)
