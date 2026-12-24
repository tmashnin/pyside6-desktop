"""Тесты примера главы 2. Запуск: QT_QPA_PLATFORM=offscreen python -m unittest test_counter -v"""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QSignalSpy
from PySide6.QtWidgets import QApplication

from counter import Counter


class CounterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_increment_emits_new_value(self):
        c = Counter()
        spy = QSignalSpy(c.changed)
        c.increment()
        c.increment(5)
        self.assertEqual(spy.count(), 2)
        self.assertEqual(spy.at(1)[0], 6)
        self.assertEqual(spy.at(1)[1], "inc")

    def test_reset_emits_zero(self):
        c = Counter()
        c.increment(3)
        spy = QSignalSpy(c.changed)
        c.reset()
        self.assertEqual(spy.count(), 1)
        self.assertEqual(spy.at(0), [0, "reset"])
        self.assertEqual(c.value, 0)


if __name__ == "__main__":
    unittest.main()
