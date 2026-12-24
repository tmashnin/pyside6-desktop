"""Логика заметок: чтение, запись, подсчёт слов и поиск. Без Qt."""

import re
from pathlib import Path


def read_note(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_note(path: Path, text: str) -> None:
    Path(path).write_text(text, encoding="utf-8")


def word_count(text: str) -> int:
    """Слова — последовательности букв, цифр и дефисов. Знаки препинания не считаются."""
    return len(re.findall(r"[^\W_]+(?:-[^\W_]+)*", text))


def find_all(text: str, query: str) -> list[int]:
    """Позиции всех вхождений запроса без учёта регистра. Пустой запрос ничего не находит."""
    if not query:
        return []
    positions = []
    start = 0
    lowered_text = text.lower()
    lowered_query = query.lower()
    while True:
        index = lowered_text.find(lowered_query, start)
        if index == -1:
            break
        positions.append(index)
        start = index + len(lowered_query)
    return positions
