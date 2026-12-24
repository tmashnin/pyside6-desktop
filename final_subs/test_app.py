"""Тесты окна итогового проекта. Запуск: QT_QPA_PLATFORM=offscreen python -m unittest test_app -v"""

import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app import MainWindow


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.folder.name) / "data"
        self.window = MainWindow(self.data_dir)

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.folder.cleanup()

    def reopen(self):
        self.window.close()
        self.window = MainWindow(self.data_dir)

    def test_add_updates_table_and_ring(self):
        self.assertIsNone(self.window.add_subscription("Netflix", "799", "RUB"))
        self.assertEqual(self.window.model.rowCount(), 1)
        self.assertEqual(self.window.ring.value(), 27)   # 799 из 3000 — 27 процентов

    def test_bad_price_is_rejected(self):
        error = self.window.add_subscription("Spotify", "abc", "RUB")
        self.assertIsNotNone(error)
        self.assertEqual(self.window.model.rowCount(), 0)

    def test_empty_name_is_rejected(self):
        self.assertIsNotNone(self.window.add_subscription("   ", "100", "RUB"))

    def test_delete_removes_row_and_updates_ring(self):
        self.window.add_subscription("Netflix", "799", "RUB")
        self.window.add_subscription("Spotify", "169", "RUB")
        self.window.delete_row(0)
        self.assertEqual(self.window.model.rowCount(), 1)
        self.assertEqual(self.window.ring.value(), round(169 / 3000 * 100))

    def test_data_survives_restart(self):
        self.window.add_subscription("Кинопоиск", "299", "RUB")
        self.reopen()
        self.assertEqual(self.window.model.rowCount(), 1)
        self.assertEqual(self.window.model.item_at(0).name, "Кинопоиск")

    def test_russian_texts_by_default(self):
        self.assertEqual(self.window.add_button.text(), "Добавить")

    def test_switch_to_english_and_back(self):
        self.window.set_language("en")
        self.assertEqual(self.window.add_button.text(), "Add")
        self.window.set_language("ru")
        self.assertEqual(self.window.add_button.text(), "Добавить")

    def test_language_choice_is_remembered(self):
        self.window.set_language("en")
        self.reopen()
        self.assertEqual(self.window.add_button.text(), "Add")
        self.window.set_language("ru")


if __name__ == "__main__":
    unittest.main()
