"""Пример главы 15 (раздел 15.16): пагинация на SQLite без Qt."""

import sqlite3


def make_db(rows: int) -> sqlite3.Connection:
    c = sqlite3.connect(":memory:")
    c.execute("CREATE TABLE payments (id INTEGER PRIMARY KEY, amount REAL NOT NULL)")
    c.executemany("INSERT INTO payments (amount) VALUES (?)", [(float(i),) for i in range(1, rows + 1)])
    return c


def page(conn: sqlite3.Connection, page_no: int, size: int = 50) -> list[tuple[int, float]]:
    """Страницы нумеруются с 1. Пустая страница — пустой список, а не ошибка."""
    if page_no < 1:
        raise ValueError("номер страницы начинается с 1")
    offset = (page_no - 1) * size
    return conn.execute(
        "SELECT id, amount FROM payments ORDER BY id LIMIT ? OFFSET ?", (size, offset)
    ).fetchall()


def page_count(conn: sqlite3.Connection, size: int = 50) -> int:
    total = conn.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
    return max(1, -(-total // size))   # округление вверх; пустая таблица — одна пустая страница
