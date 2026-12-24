"""Глава 16: ресурсы, иконка из .qrc и перевод интерфейса через QTranslator."""

import sys
from pathlib import Path

from PySide6.QtCore import QEvent, QTranslator
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget

import resources_rc  # noqa: F401 — импорт регистрирует ресурсы в Qt; сам модуль не используем

HERE = Path(__file__).resolve().parent
TRANSLATIONS = HERE / "translations"


def load_language(app: QApplication, code: str) -> QTranslator | None:
    """Ставит перевод для языка code (например, 'en'). Возвращает переводчик или None.

    Перевод нужно держать ссылкой: если переводчик уничтожится, строки снова станут русскими.
    """
    translator = QTranslator(app)
    if translator.load(f"app_{code}", str(TRANSLATIONS)):
        app.installTranslator(translator)
        return translator
    return None


class Greeter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon(":/icons/star.svg"))
        self.label = QLabel()
        self.button = QPushButton()
        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(self.button)
        self.retranslate()

    def retranslate(self):
        # Тексты задаём здесь, а не в __init__, чтобы менять их при смене языка
        self.setWindowTitle(self.tr("Приветствие"))
        self.label.setText(self.tr("Добро пожаловать!"))
        self.button.setText(self.tr("Поздороваться"))

    def changeEvent(self, event):
        # Qt присылает LanguageChange, когда установлен или снят переводчик
        if event.type() == QEvent.LanguageChange:
            self.retranslate()
        super().changeEvent(event)


def main():
    app = QApplication(sys.argv)
    load_language(app, "en")
    window = Greeter()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
