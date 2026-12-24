"""Чтение и запись CSV без Qt. Проверяется обычными тестами."""

import csv
from pathlib import Path

ENCODINGS = ("utf-8-sig", "cp1251")


def read_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    """Возвращает заголовки и строки. Пробует UTF-8, затем Windows-1251 (частый формат Excel в России)."""
    path = Path(path)
    last_error = None
    for encoding in ENCODINGS:
        try:
            text = path.read_text(encoding=encoding)
        except UnicodeDecodeError as error:
            last_error = error
            continue
        rows = list(csv.reader(text.splitlines(), delimiter=";" if _looks_semicolon(text) else ","))
        if not rows:
            raise ValueError("Файл пустой")
        headers, body = rows[0], rows[1:]
        width = len(headers)
        # Короткие строки дополняем пустыми ячейками, длинные обрезаем: таблица должна быть прямоугольной
        body = [(row + [""] * width)[:width] for row in body]
        return headers, body
    raise ValueError(f"Не удалось прочитать файл в известной кодировке: {last_error}")


def _looks_semicolon(text: str) -> bool:
    first_line = text.splitlines()[0] if text.splitlines() else ""
    return first_line.count(";") > first_line.count(",")


def write_csv(path: Path, headers: list[str], rows: list[list[str]]) -> None:
    """Сохраняет в UTF-8 с BOM, чтобы Excel правильно показывал кириллицу."""
    with Path(path).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(headers)
        writer.writerows(rows)


def parse_number(text: str) -> float | None:
    """Число из ячейки или None, если в ячейке не число."""
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def column_sum(rows: list[list[str]], index: int) -> float:
    """Сумма числовых значений столбца. Нечисловые ячейки пропускаются."""
    total = 0.0
    for row in rows:
        number = parse_number(row[index])
        if number is not None:
            total += number
    return total
