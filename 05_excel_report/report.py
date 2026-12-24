"""Отчёт в Excel без Qt: чтение продаж, сводка по категориям, запись книги. Тестируется отдельно."""

from collections import defaultdict
from pathlib import Path
from typing import Callable, Optional

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

HEADERS = ["Дата", "Товар", "Категория", "Количество", "Цена", "Сумма"]


def read_sales(path: Path) -> list[dict]:
    """Читает лист «Продажи». Строки без даты, количества или цены пропускаются."""
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        if "Продажи" not in book.sheetnames:
            raise ValueError("В файле нет листа «Продажи»")
        sheet = book["Продажи"]
        rows = []
        for values in sheet.iter_rows(min_row=2, values_only=True):
            date, item, category, qty, price = (list(values) + [None] * 5)[:5]
            if date is None or qty is None or price is None:
                continue
            rows.append({
                "date": date,
                "item": str(item),
                "category": str(category or "Без категории"),
                "qty": int(qty),
                "price": float(price),
            })
        return rows
    finally:
        book.close()


def summarize(rows: list[dict]) -> dict[str, float]:
    """Сумма продаж по категориям, от большей к меньшей."""
    totals: dict[str, float] = defaultdict(float)
    for row in rows:
        totals[row["category"]] += row["qty"] * row["price"]
    return dict(sorted(totals.items(), key=lambda pair: pair[1], reverse=True))


def write_report(
    path: Path,
    rows: list[dict],
    progress: Optional[Callable[[int, int], None]] = None,
    should_stop: Optional[Callable[[], bool]] = None,
) -> bool:
    """Записывает книгу с двумя листами. Возвращает False, если запись остановили.

    progress(done, total) вызывается после каждой строки; should_stop() проверяется там же.
    """
    book = Workbook()
    try:
        sales = book.active
        sales.title = "Продажи"
        sales.append(HEADERS)
        for cell in sales[1]:
            cell.font = Font(bold=True)

        total = len(rows)
        for done, row in enumerate(rows, start=1):
            if should_stop and should_stop():
                return False
            number = sales.max_row + 1
            sales.append([
                row["date"],
                row["item"],
                row["category"],
                row["qty"],
                row["price"],
                f"=D{number}*E{number}",  # сумма считается формулой Excel, а не Python
            ])
            if progress:
                progress(done, total)

        summary = book.create_sheet("Сводка")
        summary.append(["Категория", "Сумма"])
        for cell in summary[1]:
            cell.font = Font(bold=True)
        last = max(sales.max_row, 2)
        for category in summarize(rows):
            r = summary.max_row + 1
            summary.append([category, f"=SUMIF(Продажи!C2:C{last},A{r},Продажи!F2:F{last})"])
        book.save(path)
        return True
    finally:
        book.close()
