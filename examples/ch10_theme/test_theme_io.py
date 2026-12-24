"""Тесты примера главы 10. Запуск: python -m unittest test_theme_io -v"""

import unittest

from PySide6.QtGui import QColor

from theme_io import parse_theme


class ParseThemeTests(unittest.TestCase):
    def test_full_theme(self):
        colors, warnings = parse_theme({"name": "Ночная", "Window": "#1e1e24", "Highlight": "#4a7dff"})
        self.assertEqual(warnings, [])
        self.assertEqual(colors["Window"], QColor("#1e1e24"))
        self.assertNotIn("name", colors)

    def test_unknown_role_is_reported_not_fatal(self):
        colors, warnings = parse_theme({"Windw": "#000000", "Base": "#111111"})
        self.assertIn("Base", colors)
        self.assertNotIn("Windw", colors)
        self.assertEqual(warnings, ["неизвестная роль: Windw"])

    def test_invalid_color_is_skipped(self):
        colors, warnings = parse_theme({"Window": "#12"})
        self.assertEqual(colors, {})
        self.assertEqual(len(warnings), 1)


if __name__ == "__main__":
    unittest.main()
