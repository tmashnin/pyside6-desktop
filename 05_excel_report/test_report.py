import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook, load_workbook

import report


def make_sales(path: Path):
    book = Workbook()
    sheet = book.active
    sheet.title = "Продажи"
    sheet.append(["Дата", "Товар", "Категория", "Количество", "Цена"])
    sheet.append(["2026-12-01", "Кофе", "Напитки", 2, 300])
    sheet.append(["2026-12-01", "Чай", "Напитки", 1, 150])
    sheet.append(["2026-12-02", "Печенье", "Выпечка", 3, 80])
    sheet.append([None, "Пустая", "Выпечка", 1, 10])  # без даты — пропускается
    sheet.append(["2026-12-03", "Хлеб", None, 1, 50])  # без категории — «Без категории»
    book.save(path)
    book.close()


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.src = Path(self.folder.name) / "sales.xlsx"
        make_sales(self.src)

    def tearDown(self):
        self.folder.cleanup()

    def test_read_skips_incomplete_rows(self):
        rows = report.read_sales(self.src)
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[-1]["category"], "Без категории")

    def test_summary_sorted_by_total(self):
        rows = report.read_sales(self.src)
        totals = report.summarize(rows)
        self.assertEqual(list(totals), ["Напитки", "Выпечка", "Без категории"])
        self.assertEqual(totals["Напитки"], 750.0)
        self.assertEqual(totals["Выпечка"], 240.0)

    def test_write_creates_two_sheets_with_formulas(self):
        out = Path(self.folder.name) / "report.xlsx"
        rows = report.read_sales(self.src)
        self.assertTrue(report.write_report(out, rows))
        book = load_workbook(out)
        self.assertEqual(book.sheetnames, ["Продажи", "Сводка"])
        self.assertEqual(book["Продажи"]["F2"].value, "=D2*E2")
        self.assertIn("SUMIF", book["Сводка"]["B2"].value)
        book.close()

    def test_progress_called_for_each_row(self):
        out = Path(self.folder.name) / "report.xlsx"
        rows = report.read_sales(self.src)
        calls = []
        report.write_report(out, rows, progress=lambda d, t: calls.append((d, t)))
        self.assertEqual(calls, [(1, 4), (2, 4), (3, 4), (4, 4)])

    def test_stop_before_save_leaves_no_file(self):
        out = Path(self.folder.name) / "stopped.xlsx"
        rows = report.read_sales(self.src)
        ok = report.write_report(out, rows, should_stop=lambda: True)
        self.assertFalse(ok)
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
