"""Отчёты в Excel на PySide6: проект 5 книги (фоновая задача, прогресс, отмена)."""

import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from worker import ReportWorker


class ReportWindow(QWidget):
    start_requested = Signal(str, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Отчёты в Excel")
        self.source: Path | None = None

        self.source_label = QLabel("Файл с продажами не выбран")
        self.choose_button = QPushButton("Выбрать файл…")
        self.build_button = QPushButton("Сформировать отчёт")
        self.cancel_button = QPushButton("Отмена")
        self.bar = QProgressBar()
        self.bar.setValue(0)
        self.status = QLabel("")

        top = QHBoxLayout()
        top.addWidget(self.choose_button)
        top.addWidget(self.source_label, stretch=1)

        buttons = QHBoxLayout()
        buttons.addWidget(self.build_button)
        buttons.addWidget(self.cancel_button)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addLayout(buttons)
        layout.addWidget(self.bar)
        layout.addWidget(self.status)

        # Фоновый поток живёт всё время работы окна и получает задачи сигналом
        self.thread = QThread(self)
        self.worker = ReportWorker()
        self.worker.moveToThread(self.thread)
        self.start_requested.connect(self.worker.run)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.cancelled.connect(self.on_cancelled)
        self.worker.failed.connect(self.on_failed)
        self.thread.start()

        self.choose_button.clicked.connect(self.choose_source)
        self.build_button.clicked.connect(self.build)
        self.cancel_button.clicked.connect(self.worker.request_stop)
        self.set_busy(False)

    def set_busy(self, busy: bool):
        self.choose_button.setEnabled(not busy)
        self.build_button.setEnabled(not busy)
        self.cancel_button.setEnabled(busy)

    def choose_source(self):
        name, _ = QFileDialog.getOpenFileName(self, "Файл с продажами", "", "Excel (*.xlsx)")
        if name:
            self.source = Path(name)
            self.source_label.setText(self.source.name)

    def build(self):
        if self.source is None:
            QMessageBox.information(self, "Нет файла", "Сначала выберите файл с продажами")
            return
        target, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт", "отчёт.xlsx", "Excel (*.xlsx)")
        if not target:
            return
        self.bar.setValue(0)
        self.status.setText("Считаем…")
        self.set_busy(True)
        self.start_requested.emit(str(self.source), target)

    def on_progress(self, done: int, total: int):
        self.bar.setMaximum(total)
        self.bar.setValue(done)
        self.status.setText(f"Обработано строк: {done} из {total}")

    def on_finished(self, path: str):
        self.set_busy(False)
        self.status.setText(f"Готово: {path}")

    def on_cancelled(self):
        self.set_busy(False)
        self.status.setText("Отменено, файл не создан")

    def on_failed(self, text: str):
        self.set_busy(False)
        self.status.setText("Ошибка")
        QMessageBox.warning(self, "Не удалось создать отчёт", text)

    def shutdown(self):
        self.worker.request_stop()
        self.thread.quit()
        self.thread.wait(5000)


def main():
    app = QApplication(sys.argv)
    window = ReportWindow()
    window.resize(560, 200)
    window.show()
    app.aboutToQuit.connect(window.shutdown)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
