"""Тесты примера главы 13. Запуск: python -m unittest test_migrate -v"""

import unittest

from migrate import FORMAT_VERSION, migrate


class MigrateTests(unittest.TestCase):
    def test_v1_gets_currency_and_note(self):
        data = migrate({"version": 1, "items": [{"name": "Netflix", "price": 799}]})
        self.assertEqual(data["version"], FORMAT_VERSION)
        self.assertEqual(data["items"][0]["currency"], "RUB")
        self.assertEqual(data["items"][0]["note"], "")

    def test_v2_gets_only_note(self):
        data = migrate({"version": 2, "items": [{"name": "Spotify", "currency": "USD"}]})
        self.assertEqual(data["items"][0]["currency"], "USD")
        self.assertEqual(data["items"][0]["note"], "")

    def test_current_version_is_unchanged(self):
        src = {"version": 3, "items": [{"name": "x", "currency": "RUB", "note": "семья"}]}
        self.assertEqual(migrate(src), src)

    def test_input_is_not_mutated(self):
        src = {"version": 2, "items": [{"name": "x", "currency": "RUB"}]}
        migrate(src)
        self.assertNotIn("note", src["items"][0])

    def test_newer_file_is_rejected(self):
        with self.assertRaises(ValueError):
            migrate({"version": FORMAT_VERSION + 1, "items": []})


if __name__ == "__main__":
    unittest.main()
