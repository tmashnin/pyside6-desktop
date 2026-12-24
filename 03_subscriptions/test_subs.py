import tempfile
import unittest
from datetime import date
from pathlib import Path

from subs import Subscription, load, parse_price, save, total_monthly, validate

TODAY = date(2026, 12, 1)


class PriceTests(unittest.TestCase):
    def test_comma_decimal(self):
        self.assertEqual(parse_price("199,90"), 199.9)

    def test_empty_rejected(self):
        with self.assertRaisesRegex(ValueError, "Укажите"):
            parse_price("  ")

    def test_text_rejected(self):
        with self.assertRaisesRegex(ValueError, "числом"):
            parse_price("двести")

    def test_zero_rejected(self):
        with self.assertRaisesRegex(ValueError, "больше нуля"):
            parse_price("0")


class ValidateTests(unittest.TestCase):
    def test_valid_subscription(self):
        sub, errors = validate("Кинотеатр", "299", "ежемесячно", date(2027, 1, 5), TODAY)
        self.assertEqual(errors, [])
        self.assertEqual(sub.name, "Кинотеатр")
        self.assertEqual(sub.price, 299.0)

    def test_all_errors_reported_together(self):
        sub, errors = validate("  ", "", "каждую неделю", date(2026, 11, 1), TODAY)
        self.assertIsNone(sub)
        self.assertEqual(len(errors), 4)

    def test_past_date_rejected(self):
        _, errors = validate("Музыка", "149", "ежемесячно", date(2026, 11, 30), TODAY)
        self.assertIn("прошлом", errors[0])

    def test_name_is_stripped(self):
        sub, _ = validate("  Облако  ", "99", "ежегодно", date(2027, 1, 1), TODAY)
        self.assertEqual(sub.name, "Облако")


class MoneyTests(unittest.TestCase):
    def test_yearly_divided_by_twelve(self):
        sub = Subscription("Облако", 1200.0, "ежегодно", date(2027, 1, 1))
        self.assertAlmostEqual(sub.monthly_cost, 100.0)

    def test_total_monthly(self):
        items = [
            Subscription("A", 300.0, "ежемесячно", date(2027, 1, 1)),
            Subscription("B", 1200.0, "ежегодно", date(2027, 1, 1)),
        ]
        self.assertAlmostEqual(total_monthly(items), 400.0)


class StorageTests(unittest.TestCase):
    def test_round_trip(self):
        items = [Subscription("Музыка", 149.0, "ежемесячно", date(2027, 2, 3))]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "subs.json"
            save(path, items)
            self.assertEqual(load(path), items)

    def test_missing_file_gives_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(load(Path(folder) / "none.json"), [])

    def test_cyrillic_saved_as_text(self):
        items = [Subscription("Музыка", 149.0, "ежемесячно", date(2027, 2, 3))]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "subs.json"
            save(path, items)
            self.assertIn("Музыка", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
