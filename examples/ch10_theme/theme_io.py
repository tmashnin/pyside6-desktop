"""Пример главы 10 (раздел 10.13): читаем палитру темы из словаря и пропускаем ошибки."""

from PySide6.QtGui import QColor

KNOWN_ROLES = {"Window", "WindowText", "Base", "Highlight"}


def parse_theme(data: dict) -> tuple[dict[str, QColor], list[str]]:
    """Возвращает (цвета по ролям, предупреждения). Неверные строки пропускаются."""
    colors: dict[str, QColor] = {}
    warnings: list[str] = []
    for key, value in data.items():
        if key == "name":
            continue
        if key not in KNOWN_ROLES:
            warnings.append(f"неизвестная роль: {key}")
            continue
        color = QColor(str(value))
        if not color.isValid():
            warnings.append(f"неверный цвет для {key}: {value}")
            continue
        colors[key] = color
    return colors, warnings
