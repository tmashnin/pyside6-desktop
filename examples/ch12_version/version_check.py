"""Пример главы 12 (раздел 12.14): сравнение номеров версий."""


def parse_version(text: str) -> tuple[int, ...]:
    """'1.10.0' -> (1, 10, 0). Пробелы по краям игнорируются. Буквы не поддерживаются."""
    return tuple(int(part) for part in text.strip().split("."))


def is_newer(latest: str, current: str) -> bool:
    return parse_version(latest) > parse_version(current)
