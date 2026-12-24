"""Проверка окна и фоновой задачи без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from app import ReportWindow
from test_report import make_sales

app = QApplication.instance() or QApplication(sys.argv)


def wait_for(window, signal, timeout_ms=5000):
    """Ждёт сигнала из фонового потока, не замораживая цикл событий."""
    loop = QEventLoop()
    signal.connect(loop.quit)
    QTimer.singleShot(timeout_ms, loop.quit)
    loop.exec()


class ReportWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.src = Path(self.folder.name) / "sales.xlsx"
        make_sales(self.src)
        self.window = ReportWindow()

    def tearDown(self):
        self.window.shutdown()
        self.window.close()
        self.folder.cleanup()

    def test_buttons_disabled_while_busy(self):
        self.window.set_busy(True)
        self.assertFalse(self.window.build_button.isEnabled())
        self.assertTrue(self.window.cancel_button.isEnabled())
        self.window.set_busy(False)
        self.assertTrue(self.window.build_button.isEnabled())

    def test_build_without_source_shows_hint(self):
        with mock.patch.object(QMessageBox, "information") as info:
            self.window.build()
        info.assert_called_once()

    def test_full_run_in_background(self):
        out = Path(self.folder.name) / "отчёт.xlsx"
        self.window.source = self.src
        with mock.patch("app.QFileDialog.getSaveFileName", return_value=(str(out), "")):
            self.window.build()
        wait_for(self.window, self.window.worker.finished)
        self.assertTrue(out.exists())
        self.assertIn("Готово", self.window.status.text())
        self.assertEqual(self.window.bar.value(), 4)
        self.assertTrue(self.window.build_button.isEnabled())

    def test_cancel_leaves_no_file(self):
        out = Path(self.folder.name) / "cancelled.xlsx"
        # Нажатие «Отмена» имитируем на первом шаге прогресса: дальше задача должна остановиться
        self.window.worker.progress.connect(lambda done, total: self.window.worker.request_stop())
        self.window.start_requested.emit(str(self.src), str(out))
        wait_for(self.window, self.window.worker.cancelled)
        self.assertFalse(out.exists())
        self.assertIn("Отменено", self.window.status.text())

    def test_bad_source_reports_error(self):
        bad = Path(self.folder.name) / "bad.xlsx"
        bad.write_text("не таблица", encoding="utf-8")
        out = Path(self.folder.name) / "never.xlsx"
        with mock.patch.object(QMessageBox, "warning") as warn:
            self.window.start_requested.emit(str(bad), str(out))
            wait_for(self.window, self.window.worker.failed)
        warn.assert_called_once()
        self.assertEqual(self.window.status.text(), "Ошибка")


if __name__ == "__main__":
    unittest.main()
