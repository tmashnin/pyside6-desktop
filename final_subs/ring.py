"""Кольцо прогресса: свой виджет, нарисованный через QPainter (глава 14)."""

import sys

from PySide6.QtCore import Property, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget


class RingWidget(QWidget):
    valueChanged = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0
        self._text = ""
        self.track_color = QColor("#dddddd")
        self.bar_color = QColor("#3d6fd6")
        self.thickness = 14

    # --- данные ----------------------------------------------------------------

    def value(self) -> int:
        return self._value

    def setValue(self, value: int):
        value = max(0, min(100, int(value)))
        if value != self._value:
            self._value = value
            self.valueChanged.emit(value)
            self.update()  # попросить Qt перерисовать виджет, а не рисовать самим

    # Свойство Qt, которое умеет анимировать QPropertyAnimation (раздел 14.8)
    ringValue = Property(int, value, setValue)

    def setText(self, text: str):
        self._text = text
        self.update()

    # --- размеры -----------------------------------------------------------------

    def sizeHint(self):
        return QSize(160, 160)

    def heightForWidth(self, width: int) -> int:
        return width  # кольцо всегда квадратное

    # --- отрисовка -----------------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        side = min(self.width(), self.height())
        inset = self.thickness / 2 + 2
        rect = QRectF(
            (self.width() - side) / 2 + inset,
            (self.height() - side) / 2 + inset,
            side - 2 * inset,
            side - 2 * inset,
        )

        # Фоновая дуга — полный круг
        pen = QPen(self.track_color, self.thickness)
        pen.setCapStyle(Qt.FlatCap)
        painter.setPen(pen)
        painter.drawArc(rect, 0, 360 * 16)

        # Дуга прогресса: углы в Qt задаются в шестнадцатых долях градуса, от 3 часов против часовой стрелки
        pen.setColor(self.bar_color)
        painter.setPen(pen)
        painter.drawArc(rect, 90 * 16, -int(360 * 16 * self._value / 100))

        # Текст по центру
        painter.setPen(self.palette().windowText().color())
        font = QFont()
        font.setPointSize(max(8, side // 6))
        painter.setFont(font)
        painter.drawText(self.rect(), Qt.AlignCenter, self._text or f"{self._value}%")
        painter.end()


def main():
    app = QApplication(sys.argv)
    window = QWidget()
    window.setWindowTitle("Кольцо прогресса")
    ring = RingWidget(window)
    ring.setValue(65)
    layout = QVBoxLayout(window)
    layout.addWidget(ring)
    window.resize(240, 240)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
