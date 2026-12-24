"""Фоновое сохранение статистики в отдельном потоке, чтобы интерфейс не ждал диск."""

import json
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot


class StatsSaver(QObject):
    saved = Signal(str)   # путь к файлу после записи
    failed = Signal(str)  # текст ошибки

    def __init__(self, path: Path):
        super().__init__()
        self.path = Path(path)

    @Slot(list)
    def save(self, history: list):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else []
            data.extend(history)
            self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            self.saved.emit(str(self.path))
        except (OSError, ValueError) as error:
            self.failed.emit(str(error))
