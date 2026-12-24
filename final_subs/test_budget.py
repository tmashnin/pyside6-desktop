"""Тесты логики бюджета. Запуск: python -m unittest test_budget -v"""

import tempfile
import unittest
from pathlib import Path

from budget import DEFAULT_SETTINGS, load_settings, parse_price, save_settings, spent_percent


class PercentTests(unittest.TestCase):
    def test_half_spent(self):
        self.assertEqual(spent_percent(1500, 3000), 50)

    def test_over_limit_is_capped(self):
        self.assertEqual(spent_percent(4000, 3000), 100)

    def test_zero_limit_gives_zero(self):
        self.assertEqual(spent_percent(100, 0), 0)

    def test_nothing_spent(self):
        self.assertEqual(spent_percent(0, 3000), 0)


class PriceTests(unittest.TestCase):
    def test_comma_and_spaces(self):
        self.assertEqual(parse_price("1 299,50"), 1299.5)

    def test_bad_values(self):
        for text in ["", "abc", "0", "-5"]:
            self.assertIsNone(parse_price(text), text)


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "settings.json"

    def tearDown(self):
        self.folder.cleanup()

    def test_missing_file_gives_defaults(self):
        self.assertEqual(load_settings(self.path)[0], DEFAULT_SETTINGS)

    def test_newer_settings_file_is_not_touched(self):
        import json
        original = json.dumps({"version": 9, "limit": 1.0}, ensure_ascii=False)
        self.path.write_text(original, encoding="utf-8")
        settings, status = load_settings(self.path)
        self.assertEqual(status, "newer")
        self.assertEqual(settings, DEFAULT_SETTINGS)
        self.assertEqual(self.path.read_text(encoding="utf-8"), original)

    def test_round_trip(self):
        save_settings(self.path, {"limit": 5000.0, "language": "en"})
        loaded, _status = load_settings(self.path)
        self.assertEqual(loaded["limit"], 5000.0)
        self.assertEqual(loaded["language"], "en")
        self.assertNotIn("version", loaded)

    def test_second_save_keeps_backup(self):
        save_settings(self.path, {"limit": 1.0, "language": "ru"})
        save_settings(self.path, {"limit": 2.0, "language": "ru"})
        self.assertTrue(list((self.path.parent / "backups").glob("settings-*.json")))


if __name__ == "__main__":
    unittest.main()
