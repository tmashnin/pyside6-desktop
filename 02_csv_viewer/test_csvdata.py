import tempfile
import unittest
from pathlib import Path

from csvdata import column_sum, parse_number, read_csv, write_csv


class ReadTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.dir = Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def test_semicolon_utf8(self):
        path = self.dir / "a.csv"
        path.write_text("Дата;Сумма\n2026-01-05;120,5\n", encoding="utf-8")
        headers, rows = read_csv(path)
        self.assertEqual(headers, ["Дата", "Сумма"])
        self.assertEqual(rows, [["2026-01-05", "120,5"]])

    def test_comma_delimiter_detected(self):
        path = self.dir / "b.csv"
        path.write_text("name,price\nхлеб,50\n", encoding="utf-8")
        headers, rows = read_csv(path)
        self.assertEqual(headers, ["name", "price"])
        self.assertEqual(rows, [["хлеб", "50"]])

    def test_cp1251_fallback(self):
        path = self.dir / "c.csv"
        path.write_bytes("Товар;Цена\nмолоко;79\n".encode("cp1251"))
        headers, rows = read_csv(path)
        self.assertEqual(headers, ["Товар", "Цена"])
        self.assertEqual(rows[0][0], "молоко")

    def test_short_rows_padded(self):
        path = self.dir / "d.csv"
        path.write_text("a;b;c\n1;2\n", encoding="utf-8")
        _, rows = read_csv(path)
        self.assertEqual(rows, [["1", "2", ""]])

    def test_empty_file_rejected(self):
        path = self.dir / "e.csv"
        path.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "пустой"):
            read_csv(path)


class WriteTests(unittest.TestCase):
    def test_round_trip_keeps_cyrillic(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.csv"
            write_csv(path, ["Товар", "Цена"], [["хлеб", "50"]])
            headers, rows = read_csv(path)
            self.assertEqual(headers, ["Товар", "Цена"])
            self.assertEqual(rows, [["хлеб", "50"]])


class NumberTests(unittest.TestCase):
    def test_parse_number_variants(self):
        self.assertEqual(parse_number("12,5"), 12.5)
        self.assertEqual(parse_number(" 1 000 "), 1000.0)

    def test_parse_number_text_is_none(self):
        self.assertIsNone(parse_number("хлеб"))

    def test_column_sum_skips_text(self):
        rows = [["50"], ["хлеб"], ["12,5"]]
        self.assertAlmostEqual(column_sum(rows, 0), 62.5)


if __name__ == "__main__":
    unittest.main()
