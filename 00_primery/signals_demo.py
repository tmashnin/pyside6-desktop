"""Глава 2: сигналы и слоты. Свой сигнал, передача данных, отключение."""

import sys

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QApplication, QLabel, QSpinBox, QVBoxLayout, QWidget


class Thermometer(QObject):
    """Модель без интерфейса: знает температуру и сообщает о её изменении."""

    changed = Signal(int)  # сигнал передаёт новое значение

    def __init__(self):
        super().__init__()
        self._value = 0

    @property
    def value(self) -> int:
        return self._value

    @value.setter
    def value(self, new: int):
        if new != self._value:
            self._value = new
            self.changed.emit(new)  # сообщаем всем подписчикам


class DemoWindow(QWidget):
    def __init__(self, thermometer: Thermometer):
        super().__init__()
        self.thermometer = thermometer
        self.label = QLabel("Температура: 0")
        self.spin = QSpinBox()
        self.spin.setRange(-50, 50)

        layout = QVBoxLayout(self)
        layout.addWidget(self.spin)
        layout.addWidget(self.label)

        # Виджет подписывается на модель, модель ничего не знает о виджете
        self.spin.valueChanged.connect(self.on_spin)
        thermometer.changed.connect(self.on_changed)

    def on_spin(self, value: int):
        self.thermometer.value = value

    @Slot(int)
    def on_changed(self, value: int):
        self.label.setText(f"Температура: {value}")


def main():
    app = QApplication(sys.argv)
    window = DemoWindow(Thermometer())
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
