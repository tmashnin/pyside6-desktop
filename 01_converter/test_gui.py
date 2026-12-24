"""Проверка окна без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app import ConverterWindow

app = QApplication.instance() or QApplication(sys.argv)


class ConverterWindowTests(unittest.TestCase):
    def setUp(self):
        self.window = ConverterWindow()

    def tearDown(self):
        self.window.close()

    def test_start_shows_hint(self):
        self.assertEqual(self.window.result.text(), "Введите число")

    def test_convert_km_to_m(self):
        self.window.category.setCurrentText("Длина")
        self.window.source.setCurrentText("км")
        self.window.target.setCurrentText("м")
        self.window.value.setText("2")
        self.assertEqual(self.window.result.text(), "2 км = 2000 м")

    def test_comma_input(self):
        self.window.category.setCurrentText("Масса")
        self.window.source.setCurrentText("кг")
        self.window.target.setCurrentText("г")
        self.window.value.setText("1,5")
        self.assertEqual(self.window.result.text(), "1,5 кг = 1500 г")

    def test_bad_input_shows_error(self):
        self.window.value.setText("abc")
        self.assertTrue(self.window.result.text().startswith("Ошибка"))

    def test_category_change_refills_units(self):
        self.window.category.setCurrentText("Масса")
        units = [self.window.source.itemText(i) for i in range(self.window.source.count())]
        self.assertIn("фунт", units)
        self.assertNotIn("миля", units)


if __name__ == "__main__":
    unittest.main()
