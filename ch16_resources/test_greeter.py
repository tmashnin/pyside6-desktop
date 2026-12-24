"""Тесты главы 16: ресурсы, перевод и смена языка.

Запуск: QT_QPA_PLATFORM=offscreen python -m unittest test_greeter -v
"""

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEvent
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

import greeter
from greeter import Greeter, load_language


class ResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_icon_loads_from_resource(self):
        icon = QIcon(":/icons/star.svg")
        self.assertFalse(icon.isNull())

    def test_missing_resource_is_null(self):
        icon = QIcon(":/icons/нет-такого.svg")
        self.assertTrue(icon.isNull())


class TranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = Greeter()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()

    def test_russian_by_default(self):
        self.assertEqual(self.window.button.text(), "Поздороваться")

    def test_english_after_loading_translation(self):
        translator = load_language(self.app, "en")
        self.assertIsNotNone(translator)
        try:
            self.window.retranslate()
            self.assertEqual(self.window.button.text(), "Say hello")
            self.assertEqual(self.window.label.text(), "Welcome!")
        finally:
            self.app.removeTranslator(translator)
            self.window.retranslate()

    def test_language_change_event_updates_texts(self):
        translator = load_language(self.app, "en")
        try:
            event = QEvent(QEvent.LanguageChange)
            self.app.sendEvent(self.window, event)
            self.assertEqual(self.window.label.text(), "Welcome!")
        finally:
            self.app.removeTranslator(translator)
            self.app.sendEvent(self.window, QEvent(QEvent.LanguageChange))

    def test_missing_language_returns_none(self):
        self.assertIsNone(load_language(self.app, "xx"))
        self.assertEqual(self.window.button.text(), "Поздороваться")


if __name__ == "__main__":
    unittest.main()
