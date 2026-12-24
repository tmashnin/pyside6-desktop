"""Проверка примеров глав 1–3. Запуск: QT_QPA_PLATFORM=offscreen python3 test_primery.py"""

import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QPushButton

from hello import HelloWindow
from layout_demo import make_window
from signals_demo import DemoWindow, Thermometer

app = QApplication.instance() or QApplication(sys.argv)


class HelloTests(unittest.TestCase):
    def test_click_counts(self):
        w = HelloWindow()
        w.button.click()
        w.button.click()
        self.assertEqual(w.clicks, 2)
        self.assertEqual(w.label.text(), "Нажатий: 2")
        w.close()


class SignalTests(unittest.TestCase):
    def test_emitted_only_on_change(self):
        t = Thermometer()
        received = []
        t.changed.connect(received.append)
        t.value = 5
        t.value = 5  # то же значение: сигнала не будет
        t.value = 7
        self.assertEqual(received, [5, 7])

    def test_spin_updates_model_and_label(self):
        t = Thermometer()
        w = DemoWindow(t)
        w.spin.setValue(12)
        self.assertEqual(t.value, 12)
        self.assertEqual(w.label.text(), "Температура: 12")
        w.close()

    def test_disconnect_stops_updates(self):
        t = Thermometer()
        received = []
        slot = received.append
        t.changed.connect(slot)
        t.changed.disconnect(slot)
        t.value = 3
        self.assertEqual(received, [])


class LayoutTests(unittest.TestCase):
    def test_grid_has_ten_keys(self):
        w = make_window()
        keys = [b.text() for b in w.findChildren(QPushButton) if b.text().isdigit()]
        self.assertEqual(sorted(keys), sorted("0123456789"))
        w.close()

    def test_buttons_present(self):
        w = make_window()
        texts = {b.text() for b in w.findChildren(QPushButton)}
        self.assertTrue({"ОК", "Отмена"} <= texts)
        w.close()


if __name__ == "__main__":
    unittest.main()
