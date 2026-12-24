"""Логика бюджета и настроек без окна: доля потраченного и хранение настроек в JSON.

Используются главы 13 (JSON), 14 (кольцо показывает долю) и 15 (суммы из базы).
"""

from pathlib import Path

from backups import backup_file
from store import load, save_atomic

DEFAULT_SETTINGS = {"limit": 3000.0, "language": "ru"}


def parse_price(text: str) -> float | None:
    """'1 299,50' -> 1299.5. Пустое, нечисловое и неположительное значение -> None."""
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    try:
        value = float(cleaned)
    except ValueError:
        return None
    return value if value > 0 else None


def spent_percent(total: float, limit: float) -> int:
    """Доля потраченного в процентах для кольца: от 0 до 100."""
    if limit <= 0:
        return 0
    return max(0, min(100, round(total / limit * 100)))


def load_settings(path: Path) -> tuple[dict, str]:
    """Читает настройки: (настройки, статус из store.load). Недостающие ключи добавляются из DEFAULT_SETTINGS.

    Статус 'newer' значит, что файл записан более новой версией: сохранять поверх него нельзя.
    """
    data, status = load(path, DEFAULT_SETTINGS)
    settings = {**DEFAULT_SETTINGS, **{k: v for k, v in data.items() if k != "version"}}
    return settings, status


def save_settings(path: Path, settings: dict) -> None:
    """Сначала копия старого файла, потом атомарная запись нового."""
    backup_file(path, keep=5)
    save_atomic(path, settings)
