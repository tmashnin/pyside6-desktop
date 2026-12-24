"""Фоновая задача: читает продажи и пишет отчёт, сообщая прогресс в главный поток."""

import zipfile
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot

import report


class ReportWorker(QObject):
    progress = Signal(int, int)  # сделано, всего
    finished = Signal(str)       # путь к готовому файлу
    cancelled = Signal()
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self._stop = False

    def request_stop(self):
        # Флаг меняет главный поток, а читает фоновый; для одного bool этого достаточно
        self._stop = True

    @Slot(str, str)
    def run(self, source: str, target: str):
        self._stop = False
        try:
            rows = report.read_sales(Path(source))
            ok = report.write_report(
                Path(target),
                rows,
                progress=lambda done, total: self.progress.emit(done, total),
                should_stop=lambda: self._stop,
            )
        except zipfile.BadZipFile:
            # .xlsx — это zip-архив; файл с другим содержимым даёт BadZipFile, а не ValueError
            self.failed.emit("Файл не похож на таблицу Excel (.xlsx)")
            return
        except (OSError, KeyError, ValueError) as error:
            self.failed.emit(str(error))
            return
        if ok:
            self.finished.emit(target)
        else:
            self.cancelled.emit()
