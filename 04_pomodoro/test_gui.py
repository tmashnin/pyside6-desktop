"""Проверка окна и потока без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from app import PomodoroWindow
from saver import StatsSaver

app = QApplication.instance() or QApplication(sys.argv)


class PomodoroWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.stats = Path(self.folder.name) / "stats.json"
        self.window = PomodoroWindow(self.stats)

    def tearDown(self):
        self.window.timer.stop()
        self.window.thread.quit()
        self.window.thread.wait(3000)  # без этого Qt аварийно завершит программу
        self.window.close()
        self.folder.cleanup()

    def test_starts_at_25_minutes(self):
        self.assertEqual(self.window.label.text(), "25:00")

    def test_tick_counts_down(self):
        self.window.tick()
        self.assertEqual(self.window.label.text(), "24:59")

    def test_toggle_starts_and_stops_timer(self):
        self.window.toggle()
        self.assertTrue(self.window.timer.isActive())
        self.window.toggle()
        self.assertFalse(self.window.timer.isActive())

    def test_phase_switches_at_zero(self):
        self.window.remaining = 1
        self.window.tick()
        self.assertEqual(self.window.model.phase, "короткий перерыв")
        self.assertEqual(self.window.label.text(), "05:00")

    def test_reset_restores_phase_time(self):
        self.window.remaining = 10
        self.window.reset()
        self.assertEqual(self.window.label.text(), "25:00")

    def test_shutdown_saves_in_thread(self):
        self.window.model.finish_phase()  # одна рабочая фаза
        self.window.shutdown()
        self.assertEqual(json.loads(self.stats.read_text(encoding="utf-8")), ["работа"])

    def test_saver_appends_history(self):
        saver = StatsSaver(self.stats)
        saver.save(["работа"])
        saver.save(["работа", "короткий перерыв"])
        self.assertEqual(len(json.loads(self.stats.read_text(encoding="utf-8"))), 3)

    def test_saver_reports_error(self):
        bad = Path(self.folder.name) / "bad.json"
        bad.write_text("не json", encoding="utf-8")
        saver = StatsSaver(bad)
        errors = []
        saver.failed.connect(errors.append)
        saver.save(["работа"])
        self.assertEqual(len(errors), 1)


if __name__ == "__main__":
    unittest.main()
