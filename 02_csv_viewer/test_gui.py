"""Проверка окна без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import csvdata
from app import CsvWindow

app = QApplication.instance() or QApplication(sys.argv)

SAMPLE = "Товар;Цена;Категория\nхлеб;50;еда\nмолоко;79;еда\nшампунь;250;быт\n"


class CsvWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "goods.csv"
        self.path.write_text(SAMPLE, encoding="utf-8")
        self.window = CsvWindow()
        self.window.open_path(self.path)

    def tearDown(self):
        self.window.close()
        self.folder.cleanup()

    def test_file_loaded(self):
        self.assertEqual(self.window.proxy.rowCount(), 3)
        self.assertEqual(self.window.proxy.columnCount(), 3)
        self.assertIn("Строк: 3 из 3", self.window.status.text())

    def test_search_filters_rows(self):
        self.window.search.setText("еда")
        self.assertEqual(self.window.proxy.rowCount(), 2)
        self.assertIn("Строк: 2 из 3", self.window.status.text())

    def test_search_is_case_insensitive(self):
        self.window.search.setText("ХЛЕБ")
        self.assertEqual(self.window.proxy.rowCount(), 1)

    def test_sum_follows_visible_rows(self):
        self.window.sum_column.setCurrentIndex(1)  # столбец «Цена»
        self.assertIn("Сумма «Цена»: 379", self.window.status.text())
        self.window.search.setText("еда")
        self.assertIn("Сумма «Цена»: 129", self.window.status.text())

    def test_sort_by_price_is_numeric(self):
        # Как текст «250» меньше «79», а как число — больше. Проверяем число.
        self.window.proxy.sort(1, Qt.DescendingOrder)
        first = self.window.proxy.index(0, 0).data()
        self.assertEqual(first, "шампунь")

    def test_source_data_unchanged_by_filter(self):
        self.window.search.setText("быт")
        self.assertEqual(self.window.model.rowCount(), 3)

    def test_save_visible_writes_only_filtered(self):
        self.window.search.setText("еда")
        out = Path(self.folder.name) / "out.csv"
        csvdata.write_csv(out, self.window.model.headers, self.window.visible_rows())
        headers, rows = csvdata.read_csv(out)
        self.assertEqual(headers, ["Товар", "Цена", "Категория"])
        self.assertEqual([row[0] for row in rows], ["хлеб", "молоко"])

    def test_broken_file_does_not_crash(self):
        bad = Path(self.folder.name) / "empty.csv"
        bad.write_text("", encoding="utf-8")
        # Сообщение об ошибке открывает модальное окно; подменяем его, чтобы тест не ждал
        from PySide6 import QtWidgets
        original = QtWidgets.QMessageBox.warning
        QtWidgets.QMessageBox.warning = staticmethod(lambda *a, **k: None)
        try:
            self.window.open_path(bad)
        finally:
            QtWidgets.QMessageBox.warning = original
        self.assertEqual(self.window.proxy.rowCount(), 3)  # старые данные остались


if __name__ == "__main__":
    unittest.main()
