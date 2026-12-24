"""Проверка окна без показа на экране. Запуск: QT_QPA_PLATFORM=offscreen python test_gui.py"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings
from PySide6.QtGui import QCloseEvent, QKeySequence, QTextCursor
from PySide6.QtWidgets import QApplication, QMessageBox, QTextEdit

from app import NotesWindow

app = QApplication.instance() or QApplication(sys.argv)


def find_action(window, text):
    for action in window.menuBar().actions():
        for sub in action.menu().actions():
            if sub.text() == text:
                return sub
    raise AssertionError(f"Нет пункта меню: {text}")


class NotesWindowTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.settings = QSettings(str(Path(self.folder.name) / "test.ini"), QSettings.IniFormat)
        self.window = NotesWindow(self.settings)

    def tearDown(self):
        self.window.editor.document().setModified(False)
        self.window.close()
        self.folder.cleanup()

    def test_start_title(self):
        self.assertEqual(self.window.windowTitle(), "Без названия — Заметки")

    def test_typing_marks_modified(self):
        self.window.editor.insertPlainText("черновик")
        self.assertTrue(self.window.is_modified())
        self.assertIn("*", self.window.windowTitle())

    def test_word_count_in_status(self):
        self.window.editor.setPlainText("два слова")
        self.assertEqual(self.window.statusBar().currentMessage(), "Слов: 2")

    def test_save_as_then_title_shows_name(self):
        path = Path(self.folder.name) / "идеи.txt"
        with mock.patch("app.QFileDialog.getSaveFileName", return_value=(str(path), "")):
            self.assertTrue(self.window.save_note_as())
        self.assertEqual(path.read_text(encoding="utf-8"), "")
        self.assertEqual(self.window.windowTitle(), "идеи.txt — Заметки")

    def test_find_next_selects_match(self):
        self.window.editor.setPlainText("кот, пёс, кот")
        self.window.last_query = "кот"
        self.assertTrue(self.window.find_next())
        self.assertEqual(self.window.editor.textCursor().selectedText(), "кот")

    def test_find_wraps_to_start(self):
        self.window.editor.setPlainText("кот")
        self.window.last_query = "кот"
        self.window.editor.moveCursor(QTextCursor.End)
        self.assertTrue(self.window.find_next())

    def test_find_missing_reports_status(self):
        self.window.editor.setPlainText("кот")
        self.window.last_query = "собака"
        self.assertFalse(self.window.find_next())
        self.assertEqual(self.window.statusBar().currentMessage(), "Не найдено")

    def test_new_note_discard_clears_text(self):
        self.window.editor.setPlainText("важное")
        self.window.editor.document().setModified(True)
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.Discard):
            self.window.new_note()
        self.assertEqual(self.window.editor.toPlainText(), "")

    def test_new_note_cancel_keeps_text(self):
        self.window.editor.setPlainText("важное")
        self.window.editor.document().setModified(True)
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.Cancel):
            self.window.new_note()
        self.assertEqual(self.window.editor.toPlainText(), "важное")

    def test_close_with_changes_can_be_cancelled(self):
        self.window.editor.setPlainText("важное")
        self.window.editor.document().setModified(True)
        event = QCloseEvent()
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.Cancel):
            self.window.closeEvent(event)
        self.assertFalse(event.isAccepted())

    def test_failed_save_keeps_window_open(self):
        self.window.path = Path(self.folder.name) / "note.txt"
        self.window.editor.setPlainText("важное")
        self.window.editor.document().setModified(True)
        with mock.patch("app.notes.write_note", side_effect=OSError("нет места")), \
                mock.patch.object(QMessageBox, "critical") as critical:
            self.assertFalse(self.window.save_note())
        critical.assert_called_once()
        self.assertTrue(self.window.editor.document().isModified())
        self.assertEqual(self.window.editor.toPlainText(), "важное")

        event = QCloseEvent()
        with mock.patch.object(QMessageBox, "question", return_value=QMessageBox.Save), \
                mock.patch("app.notes.write_note", side_effect=OSError("нет места")), \
                mock.patch.object(QMessageBox, "critical"):
            self.window.closeEvent(event)
        self.assertFalse(event.isAccepted())

    def test_close_without_changes_accepted(self):
        event = QCloseEvent()
        self.window.closeEvent(event)
        self.assertTrue(event.isAccepted())

    def test_shortcuts_are_standard(self):
        self.assertEqual(find_action(self.window, "&Сохранить").shortcut(), QKeySequence.Save)
        self.assertEqual(find_action(self.window, "&Найти…").shortcut(), QKeySequence.Find)

    def test_wrap_toggle(self):
        self.window.wrap_action.setChecked(False)
        self.assertEqual(self.window.editor.lineWrapMode(), QTextEdit.NoWrap)
        self.window.wrap_action.setChecked(True)
        self.assertEqual(self.window.editor.lineWrapMode(), QTextEdit.WidgetWidth)

    def test_theme_choice_saved(self):
        self.window.set_theme("тёмная")
        self.assertEqual(self.settings.value("theme"), "тёмная")
        self.assertTrue(self.window.theme_actions["тёмная"].isChecked())
        self.assertFalse(self.window.theme_actions["светлая"].isChecked())

    def test_dark_palette_is_applied(self):
        from PySide6.QtGui import QPalette
        self.window.set_theme("тёмная")
        self.assertLess(app.palette().color(QPalette.Window).lightness(), 100)
        self.window.set_theme("светлая")
        self.assertGreater(app.palette().color(QPalette.Window).lightness(), 200)

    def test_theme_restored_on_start(self):
        self.settings.setValue("theme", "тёмная")
        again = NotesWindow(self.settings)
        self.assertEqual(again.theme, "тёмная")
        again.close()

    def test_font_size_changes_and_clamps(self):
        for _ in range(40):
            self.window.bigger_font()
        self.assertEqual(self.window.font_pt, 24)  # верхняя граница
        for _ in range(40):
            self.window.smaller_font()
        self.assertEqual(self.window.font_pt, 8)   # нижняя граница
        self.assertEqual(self.window.editor.font().pointSize(), 8)


if __name__ == "__main__":
    unittest.main()
