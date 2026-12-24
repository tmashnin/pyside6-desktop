"""Глава 1: первое окно. Кнопка считает нажатия."""

import sys

from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget


class HelloWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Привет, PySide6")
        self.clicks = 0

        self.label = QLabel("Вы ещё ни разу не нажали кнопку")
        self.button = QPushButton("Нажми меня")
        self.button.clicked.connect(self.on_click)

        layout = QVBoxLayout(self)
        layout.addWidget(self.label)
        layout.addWidget(self.button)

    def on_click(self):
        self.clicks += 1
        self.label.setText(f"Нажатий: {self.clicks}")


def main():
    app = QApplication(sys.argv)
    window = HelloWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
