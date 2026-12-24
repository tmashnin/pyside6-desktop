"""Темы оформления: палитра для светлой и тёмной темы и размер шрифта. Без окна."""

from PySide6.QtGui import QColor, QFont, QPalette

LIGHT = "светлая"
DARK = "тёмная"
THEMES = (LIGHT, DARK)

MIN_FONT_PT = 8
MAX_FONT_PT = 24
DEFAULT_FONT_PT = 12


def palette_for(theme: str) -> QPalette:
    """Палитра для темы. Палитра, а не таблица стилей: работает со всеми виджетами сразу."""
    palette = QPalette()
    if theme == DARK:
        palette.setColor(QPalette.Window, QColor("#1e1e22"))
        palette.setColor(QPalette.WindowText, QColor("#e6e6e6"))
        palette.setColor(QPalette.Base, QColor("#2a2a30"))
        palette.setColor(QPalette.AlternateBase, QColor("#25252a"))
        palette.setColor(QPalette.Text, QColor("#e6e6e6"))
        palette.setColor(QPalette.Button, QColor("#33333a"))
        palette.setColor(QPalette.ButtonText, QColor("#e6e6e6"))
        palette.setColor(QPalette.Highlight, QColor("#3d6fd6"))
        palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    return palette


def clamp_font_size(size: int) -> int:
    """Размер шрифта не выходит за пределы, при которых текст остаётся читаемым."""
    return max(MIN_FONT_PT, min(MAX_FONT_PT, size))


def editor_font(size: int) -> QFont:
    font = QFont()
    font.setPointSize(clamp_font_size(size))
    return font
