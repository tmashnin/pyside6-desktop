"""Пример главы 3 (раздел 3.15): строка поиска и кнопка перестраиваются по ширине окна."""

from PySide6.QtWidgets import QApplication, QGridLayout, QLineEdit, QPushButton, QWidget


class AdaptiveBar(QWidget):
    WIDE_FROM = 600  # порог в пикселях

    def __init__(self):
        super().__init__()
        self.search = QLineEdit()
        self.button = QPushButton("Найти")
        self.grid = QGridLayout(self)
        self.relayout(self.WIDE_FROM)

    def relayout(self, width: int):
        self.grid.removeWidget(self.search)
        self.grid.removeWidget(self.button)
        if width >= self.WIDE_FROM:
            self.grid.addWidget(self.search, 0, 0)
            self.grid.addWidget(self.button, 0, 1)
        else:
            self.grid.addWidget(self.search, 0, 0, 1, 2)
            self.grid.addWidget(self.button, 1, 0, 1, 2)

    def resizeEvent(self, event):
        self.relayout(event.size().width())
        super().resizeEvent(event)
