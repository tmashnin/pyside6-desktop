"""Заметки на PySide6: проект 6 книги (меню, горячие клавиши, диалоги, поиск)."""

import sys
from pathlib import Path

from PySide6.QtCore import QSettings
from PySide6.QtGui import QAction, QActionGroup, QKeySequence, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMessageBox,
    QTextEdit,
)

import notes
import themes


class NotesWindow(QMainWindow):
    def __init__(self, settings: QSettings | None = None):
        super().__init__()
        self.path: Path | None = None
        self.last_query = ""

        self.editor = QTextEdit()
        self.setCentralWidget(self.editor)
        self.editor.document().modificationChanged.connect(self.update_title)
        self.editor.textChanged.connect(self.update_status)

        # Настройки передаются снаружи, чтобы тесты не трогали настоящие настройки пользователя
        self.settings = settings or QSettings("pyside6-book", "Notes")
        self.theme = self.settings.value("theme", themes.LIGHT)
        self.font_pt = int(self.settings.value("font_pt", themes.DEFAULT_FONT_PT))

        self.build_menus()
        self.apply_theme(self.theme)
        self.apply_font()
        self.update_title()
        self.update_status()
        self.resize(720, 480)

    # --- меню и горячие клавиши -------------------------------------------

    def build_menus(self):
        file_menu = self.menuBar().addMenu("&Файл")
        self.add_action(file_menu, "&Новая", self.new_note, QKeySequence.New)
        self.add_action(file_menu, "&Открыть…", self.open_note, QKeySequence.Open)
        file_menu.addSeparator()
        self.add_action(file_menu, "&Сохранить", self.save_note, QKeySequence.Save)
        self.add_action(file_menu, "Сохранить &как…", self.save_note_as, QKeySequence.SaveAs)
        file_menu.addSeparator()
        self.add_action(file_menu, "&Выход", self.close, QKeySequence.Quit)

        edit_menu = self.menuBar().addMenu("&Правка")
        self.add_action(edit_menu, "&Найти…", self.find_text, QKeySequence.Find)
        self.add_action(edit_menu, "Найти &далее", self.find_next, QKeySequence.FindNext)

        view_menu = self.menuBar().addMenu("&Вид")
        self.wrap_action = QAction("&Перенос строк", self, checkable=True, checked=True)
        self.wrap_action.toggled.connect(self.set_wrap)
        view_menu.addAction(self.wrap_action)
        view_menu.addSeparator()

        # Группа не даёт отметить сразу две темы: выбор всегда один
        theme_menu = view_menu.addMenu("&Тема")
        self.theme_group = QActionGroup(self)
        self.theme_actions = {}
        for name in themes.THEMES:
            action = QAction(name.capitalize(), self, checkable=True)
            action.setActionGroup(self.theme_group)
            action.triggered.connect(lambda _checked=False, n=name: self.set_theme(n))
            theme_menu.addAction(action)
            self.theme_actions[name] = action

        view_menu.addSeparator()
        self.add_action(view_menu, "&Увеличить шрифт", self.bigger_font, "Ctrl++")
        self.add_action(view_menu, "&Уменьшить шрифт", self.smaller_font, "Ctrl+-")

        help_menu = self.menuBar().addMenu("&Справка")
        self.add_action(help_menu, "&О программе", self.show_about)

    def add_action(self, menu, text, slot, shortcut=None):
        action = QAction(text, self)
        if shortcut is not None:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(slot)
        menu.addAction(action)
        return action

    # --- состояние окна ----------------------------------------------------

    def is_modified(self) -> bool:
        return self.editor.document().isModified()

    def update_title(self, *_):
        name = self.path.name if self.path else "Без названия"
        mark = " *" if self.is_modified() else ""
        self.setWindowTitle(f"{name}{mark} — Заметки")

    def update_status(self, *_):
        count = notes.word_count(self.editor.toPlainText())
        self.statusBar().showMessage(f"Слов: {count}")

    # --- оформление --------------------------------------------------------

    def apply_theme(self, theme: str):
        self.theme = theme
        QApplication.instance().setPalette(themes.palette_for(theme))
        self.theme_actions[theme].setChecked(True)

    def set_theme(self, theme: str):
        self.apply_theme(theme)
        self.settings.setValue("theme", theme)

    def apply_font(self):
        self.font_pt = themes.clamp_font_size(self.font_pt)
        self.editor.setFont(themes.editor_font(self.font_pt))

    def bigger_font(self):
        self.font_pt = themes.clamp_font_size(self.font_pt + 1)
        self.apply_font()
        self.settings.setValue("font_pt", self.font_pt)

    def smaller_font(self):
        self.font_pt = themes.clamp_font_size(self.font_pt - 1)
        self.apply_font()
        self.settings.setValue("font_pt", self.font_pt)

    def set_wrap(self, enabled: bool):
        mode = QTextEdit.WidgetWidth if enabled else QTextEdit.NoWrap
        self.editor.setLineWrapMode(mode)

    # --- файлы ---------------------------------------------------------------

    def confirm_discard(self) -> bool:
        """True, если можно терять несохранённые изменения."""
        if not self.is_modified():
            return True
        answer = QMessageBox.question(
            self,
            "Несохранённые изменения",
            "Сохранить изменения перед тем, как продолжить?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
        )
        if answer == QMessageBox.Save:
            return self.save_note()
        return answer == QMessageBox.Discard

    def new_note(self):
        if not self.confirm_discard():
            return
        self.path = None
        self.editor.clear()
        self.editor.document().setModified(False)
        self.update_title()

    def open_note(self):
        if not self.confirm_discard():
            return
        name, _ = QFileDialog.getOpenFileName(self, "Открыть заметку", "", "Текст (*.txt)")
        if name:
            self.load(Path(name))

    def load(self, path: Path):
        self.path = path
        self.editor.setPlainText(notes.read_note(path))
        self.editor.document().setModified(False)
        self.update_title()

    def save_note(self) -> bool:
        if self.path is None:
            return self.save_note_as()
        try:
            notes.write_note(self.path, self.editor.toPlainText())
        except OSError as error:
            # Текст остаётся в редакторе: окно не должно закрыться и потерять его
            QMessageBox.critical(self, "Не удалось сохранить", f"{self.path}\n{error}")
            return False
        self.editor.document().setModified(False)
        # Сигнал modificationChanged не придёт, если флаг уже был сброшен, поэтому обновляем заголовок сами
        self.update_title()
        return True

    def save_note_as(self) -> bool:
        name, _ = QFileDialog.getSaveFileName(self, "Сохранить заметку", "", "Текст (*.txt)")
        if not name:
            return False
        self.path = Path(name)
        return self.save_note()

    # --- поиск -----------------------------------------------------------------

    def find_text(self):
        query, ok = QInputDialog.getText(self, "Найти", "Текст:", text=self.last_query)
        if ok and query:
            self.last_query = query
            self.find_next()

    def find_next(self) -> bool:
        if not self.last_query:
            self.find_text()
            return False
        found = self.editor.find(self.last_query)
        if not found:
            # Дошли до конца: начинаем с начала документа
            self.editor.moveCursor(QTextCursor.Start)
            found = self.editor.find(self.last_query)
        self.statusBar().showMessage("Найдено" if found else "Не найдено", 3000)
        return found

    # --- закрытие ------------------------------------------------------------------

    def closeEvent(self, event):
        if self.confirm_discard():
            event.accept()
        else:
            event.ignore()

    def show_about(self):
        QMessageBox.about(self, "О программе", "Заметки: учебный пример для книги по PySide6.")


def main():
    app = QApplication(sys.argv)
    # Стиль Fusion одинаково рисует светлую и тёмную палитры на всех системах
    app.setStyle("Fusion")
    window = NotesWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
