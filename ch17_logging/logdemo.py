"""Глава 17: окно, которое пишет в журнал и умеет ломаться на заказ."""

import logging
import sys
from pathlib import Path

from PySide6.QtCore import qWarning
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget

from log_setup import install_excepthook, install_qt_handler, setup_logging

log = logging.getLogger("logdemo")


class LogDemoWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Журнал")
        self.status = QLabel("Готово")
        self.warn_button = QPushButton("Предупреждение")
        self.fail_button = QPushButton("Сломать слот")
        layout = QVBoxLayout(self)
        layout.addWidget(self.status)
        layout.addWidget(self.warn_button)
        layout.addWidget(self.fail_button)
        self.warn_button.clicked.connect(self.on_warn)
        self.fail_button.clicked.connect(self.on_fail)

    def on_warn(self):
        log.warning("Нажата кнопка предупреждения")
        qWarning("Сообщение из Qt")  # попадёт в журнал через install_qt_handler
        self.status.setText("Предупреждение записано")

    def on_fail(self):
        log.info("Нажата кнопка с ошибкой")
        # Ошибка в слоте не остановит программу: её перехватит install_excepthook
        raise ValueError("Ошибка, которую нужно найти в журнале")


def main():
    log_path = setup_logging(Path.home() / ".pyside6-logdemo")
    install_excepthook()
    install_qt_handler()
    app = QApplication(sys.argv)
    log.info("Программа запущена, журнал: %s", log_path)
    window = LogDemoWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
