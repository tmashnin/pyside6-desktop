"""Тесты главы 17: журнал, перехват ошибок и сообщения Qt.

Запуск: QT_QPA_PLATFORM=offscreen python -m unittest test_log_setup -v
"""

import logging
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QtMsgType
from PySide6.QtWidgets import QApplication

import log_setup
from log_setup import (
    QT_TO_LOGGING,
    install_excepthook,
    qt_message_handler,
    setup_logging,
)
from logdemo import LogDemoWindow


class LogTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.log_dir = Path(self.folder.name) / "logs"
        self.root = logging.getLogger()
        self.saved_handlers = list(self.root.handlers)
        self.saved_level = self.root.level
        self.saved_excepthook = sys.excepthook

    def tearDown(self):
        for handler in list(self.root.handlers):
            if handler not in self.saved_handlers:
                handler.close()
                self.root.removeHandler(handler)
        self.root.setLevel(self.saved_level)
        sys.excepthook = self.saved_excepthook
        self.folder.cleanup()

    def read_log(self, path: Path) -> str:
        for handler in self.root.handlers:
            handler.flush()
        return path.read_text(encoding="utf-8")


class SetupLoggingTests(LogTestCase):
    def test_creates_log_file_and_writes_message(self):
        path = setup_logging(self.log_dir)
        logging.getLogger("test").info("привет, журнал")
        self.assertTrue(path.exists())
        self.assertIn("привет, журнал", self.read_log(path))

    def test_second_call_does_not_duplicate_handler(self):
        setup_logging(self.log_dir)
        count = len(self.root.handlers)
        setup_logging(self.log_dir)
        self.assertEqual(len(self.root.handlers), count)

    def test_level_filters_debug_messages(self):
        path = setup_logging(self.log_dir, level=logging.INFO)
        logging.getLogger("test").debug("скрытое сообщение")
        logging.getLogger("test").info("видимое сообщение")
        text = self.read_log(path)
        self.assertNotIn("скрытое сообщение", text)
        self.assertIn("видимое сообщение", text)

    def test_creates_missing_folder(self):
        nested = self.log_dir / "a" / "b"
        path = setup_logging(nested)
        self.assertTrue(nested.is_dir())
        self.assertEqual(path.parent, nested)


class UncaughtErrorTests(LogTestCase):
    def test_excepthook_writes_traceback(self):
        path = setup_logging(self.log_dir)
        install_excepthook()
        try:
            raise KeyError("ключ")
        except KeyError:
            sys.excepthook(*sys.exc_info())
        text = self.read_log(path)
        self.assertIn("Необработанная ошибка", text)
        self.assertIn("KeyError", text)
        self.assertIn("Traceback", text)

    def test_keyboard_interrupt_is_not_logged(self):
        path = setup_logging(self.log_dir)
        install_excepthook()
        saved_stderr = sys.stderr
        try:
            sys.stderr = open(os.devnull, "w", encoding="utf-8")
            log_setup._log_uncaught(KeyboardInterrupt, KeyboardInterrupt(), None)
        finally:
            sys.stderr.close()
            sys.stderr = saved_stderr
        self.assertNotIn("Необработанная ошибка", self.read_log(path))


class QtMessageTests(LogTestCase):
    def test_levels_map_to_logging(self):
        self.assertEqual(QT_TO_LOGGING[QtMsgType.QtWarningMsg], logging.WARNING)
        self.assertEqual(QT_TO_LOGGING[QtMsgType.QtCriticalMsg], logging.ERROR)
        self.assertEqual(QT_TO_LOGGING[QtMsgType.QtFatalMsg], logging.CRITICAL)

    def test_handler_sends_qt_message_to_qt_logger(self):
        path = setup_logging(self.log_dir, level=logging.DEBUG)
        qt_message_handler(QtMsgType.QtWarningMsg, None, "сообщение от Qt")
        text = self.read_log(path)
        self.assertIn("WARNING", text)
        self.assertIn("qt: сообщение от Qt", text)


class DemoWindowTests(LogTestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_failing_slot_is_logged(self):
        path = setup_logging(self.log_dir)
        install_excepthook()
        window = LogDemoWindow()
        try:
            window.fail_button.click()
        finally:
            window.close()
            window.deleteLater()
        text = self.read_log(path)
        self.assertIn("Необработанная ошибка", text)
        self.assertIn("ValueError", text)

    def test_warning_button_updates_status_and_logs(self):
        path = setup_logging(self.log_dir)
        window = LogDemoWindow()
        try:
            window.warn_button.click()
            self.assertEqual(window.status.text(), "Предупреждение записано")
        finally:
            window.close()
            window.deleteLater()
        self.assertIn("Нажата кнопка предупреждения", self.read_log(path))


if __name__ == "__main__":
    unittest.main()
