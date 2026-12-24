"""Пример главы 2 (раздел 2.13): счётчик, который сообщает о каждом изменении."""

from PySide6.QtCore import QObject, Signal


class Counter(QObject):
    changed = Signal(int, str)   # новое значение и причина изменения

    def __init__(self):
        super().__init__()
        self._value = 0

    @property
    def value(self) -> int:
        return self._value

    def increment(self, step: int = 1):
        self._value += step
        self.changed.emit(self._value, "inc")

    def reset(self):
        self._value = 0
        self.changed.emit(0, "reset")
