"""Глава 3: компоновки. Форма, сетка кнопок и растяжение."""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


def make_window() -> QWidget:
    window = QWidget()
    window.setWindowTitle("Компоновки")

    # Форма: подписи слева, поля справа; растягиваются вместе с окном
    form = QFormLayout()
    form.addRow("Имя:", QLineEdit())
    form.addRow("Город:", QLineEdit())

    # Сетка калькулятора: кнопки в строках и столбцах, а не с координатами
    grid = QGridLayout()
    keys = ["7", "8", "9", "4", "5", "6", "1", "2", "3", "0"]
    for index, key in enumerate(keys):
        row, col = divmod(index, 3)
        grid.addWidget(QPushButton(key), row, col)

    # Строка кнопок внизу: растяжение прижимает их к правому краю
    buttons = QHBoxLayout()
    buttons.addStretch(1)
    buttons.addWidget(QPushButton("Отмена"))
    buttons.addWidget(QPushButton("ОК"))

    # Текст занимает всё свободное место: stretch=1 у большого виджета
    layout = QVBoxLayout(window)
    layout.addLayout(form)
    layout.addLayout(grid)
    layout.addWidget(QTextEdit(), stretch=1)
    layout.addLayout(buttons)
    return window


def main():
    app = QApplication(sys.argv)
    window = make_window()
    window.resize(360, 480)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
