"""Тесты примера главы 9. Запуск: python -m unittest test_sheet_name -v"""

import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from sheet_name import safe_sheet_title, write_by_month


class SheetTitleTests(unittest.TestCase):
    def test_forbidden_characters_replaced(self):
        self.assertEqual(safe_sheet_title("Март/2026", set()), "Март_2026")

    def test_long_title_cut_to_31(self):
        self.assertEqual(len(safe_sheet_title("А" * 40, set())), 31)

    def test_duplicates_get_numbers(self):
        used: set[str] = set()
        first = safe_sheet_title("Январь", used)
        second = safe_sheet_title("январь", used)
        self.assertEqual(first, "Январь")
        self.assertEqual(second, "январь (2)")

    def test_empty_title_gets_default(self):
        self.assertEqual(safe_sheet_title("   ", set()), "Лист")


class WriteByMonthTests(unittest.TestCase):
    def test_sheets_are_written_with_safe_names(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            write_by_month(path, {"Март/2026": [["01.03", "Чай", 2, 100, "=C2*D2"]]})
            wb = load_workbook(path)
            self.assertEqual(wb.sheetnames, ["Март_2026"])
            self.assertEqual(wb["Март_2026"]["E2"].value, "=C2*D2")


if __name__ == "__main__":
    unittest.main()
