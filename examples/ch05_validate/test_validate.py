"""Тесты примера главы 5. Запуск: python -m unittest test_validate -v"""

import unittest

from validate import validate_name, validate_price


class PriceTests(unittest.TestCase):
    def test_comma_and_space_are_accepted(self):
        self.assertEqual(validate_price("1 299,50"), (1299.5, None))

    def test_empty_gives_message(self):
        self.assertEqual(validate_price("   "), (None, "Укажите цену"))

    def test_letters_are_rejected(self):
        value, error = validate_price("abc")
        self.assertIsNone(value)
        self.assertIn("числом", error)

    def test_zero_and_negative_are_rejected(self):
        self.assertEqual(validate_price("0")[1], "Цена должна быть больше нуля")
        self.assertEqual(validate_price("-5")[1], "Цена должна быть больше нуля")


class NameTests(unittest.TestCase):
    existing = [(1, "Netflix"), (2, "Spotify")]

    def test_free_name_is_ok(self):
        self.assertIsNone(validate_name("Кинопоиск", self.existing))

    def test_duplicate_ignores_case_and_spaces(self):
        self.assertIsNotNone(validate_name("  netflix ", self.existing))

    def test_editing_same_record_is_ok(self):
        self.assertIsNone(validate_name("Netflix", self.existing, ignore_id=1))

    def test_empty_name(self):
        self.assertEqual(validate_name("  ", self.existing), "Укажите название")


if __name__ == "__main__":
    unittest.main()
