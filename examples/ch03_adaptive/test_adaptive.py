"""Тесты примера главы 3. Запуск: QT_QPA_PLATFORM=offscreen python -m unittest test_adaptive -v"""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from adaptive import AdaptiveBar


class AdaptiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.bar = AdaptiveBar()

    def tearDown(self):
        self.bar.close()
        self.bar.deleteLater()

    def test_wide_puts_button_beside_search(self):
        self.bar.relayout(800)
        self.assertIs(self.bar.grid.itemAtPosition(0, 1).widget(), self.bar.button)
        self.assertIs(self.bar.grid.itemAtPosition(0, 0).widget(), self.bar.search)

    def test_narrow_puts_button_below_search(self):
        self.bar.relayout(300)
        self.assertIs(self.bar.grid.itemAtPosition(1, 0).widget(), self.bar.button)
        self.assertIs(self.bar.grid.itemAtPosition(0, 0).widget(), self.bar.search)

    def test_widgets_are_moved_not_recreated(self):
        search_before = self.bar.search
        self.bar.relayout(300)
        self.bar.relayout(800)
        self.assertIs(self.bar.search, search_before)
        self.assertEqual(self.bar.grid.count(), 2)


if __name__ == "__main__":
    unittest.main()
