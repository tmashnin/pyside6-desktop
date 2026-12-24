"""Проверка окна без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

import subs
from app import SubscriptionWindow

app = QApplication.instance() or QApplication(sys.argv)
TODAY = date(2026, 12, 1)


class SubscriptionWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.data_file = Path(self.folder.name) / "subs.json"
        self.window = SubscriptionWindow(self.data_file, today=TODAY)

    def tearDown(self):
        self.window.close()
        self.folder.cleanup()

    def fill(self, name, price):
        self.window.name.setText(name)
        self.window.price.setText(price)

    def test_add_valid_subscription(self):
        self.fill("Музыка", "149")
        self.window.add_subscription()
        self.assertEqual(self.window.list.count(), 1)
        self.assertEqual(self.window.errors.text(), "")
        self.assertEqual(subs.load(self.data_file)[0].name, "Музыка")

    def test_invalid_form_shows_errors_and_saves_nothing(self):
        self.fill("", "abc")
        self.window.add_subscription()
        self.assertIn("название", self.window.errors.text())
        self.assertIn("числом", self.window.errors.text())
        self.assertFalse(self.data_file.exists())

    def test_fields_cleared_after_add(self):
        self.fill("Музыка", "149")
        self.window.add_subscription()
        self.assertEqual(self.window.name.text(), "")
        self.assertEqual(self.window.price.text(), "")

    def test_total_updates(self):
        self.fill("Облако", "1200")
        self.window.period.setCurrentText("ежегодно")
        self.window.add_subscription()
        self.assertIn("100,00", self.window.total.text())

    def test_delete_selected(self):
        self.fill("Музыка", "149")
        self.window.add_subscription()
        self.window.list.setCurrentRow(0)
        self.window.delete_selected()
        self.assertEqual(self.window.list.count(), 0)
        self.assertEqual(subs.load(self.data_file), [])

    def test_delete_without_selection_warns(self):
        self.window.delete_selected()
        self.assertIn("выберите", self.window.errors.text().lower())

    def test_data_loaded_on_start(self):
        self.fill("Музыка", "149")
        self.window.add_subscription()
        again = SubscriptionWindow(self.data_file, today=TODAY)
        self.assertEqual(again.list.count(), 1)
        again.close()


if __name__ == "__main__":
    unittest.main()
