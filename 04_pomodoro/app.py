"""Таймер Помодоро на PySide6: проект 4 книги (QTimer, поток, системный лоток)."""

import sys
from pathlib import Path

from PySide6.QtCore import QEventLoop, QThread, QTimer, Signal
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMenu,
    QPushButton,
    QStyle,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from pomodoro import WORK, Pomodoro, format_time
from saver import StatsSaver

STATS_FILE = Path.home() / "pomodoro_stats.json"


class PomodoroWindow(QWidget):
    save_requested = Signal(list)

    def __init__(self, stats_file: Path = STATS_FILE):
        super().__init__()
        self.setWindowTitle("Помодоро")
        self.model = Pomodoro()
        self.remaining = self.model.phase_seconds()
        self.running = False

        self.label = QLabel()
        self.label.setStyleSheet("font-size: 48px;")
        self.phase_label = QLabel()
        self.start_button = QPushButton("Старт")
        self.reset_button = QPushButton("Сброс")
        self.skip_button = QPushButton("Пропустить")

        layout = QVBoxLayout(self)
        layout.addWidget(self.phase_label)
        layout.addWidget(self.label)
        layout.addWidget(self.start_button)
        layout.addWidget(self.reset_button)
        layout.addWidget(self.skip_button)

        # QTimer шлёт сигнал каждую секунду в главном потоке, интерфейс не блокируется
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.tick)

        # Сохранение статистики живёт в отдельном потоке
        self.thread = QThread(self)
        self.saver = StatsSaver(stats_file)
        self.saver.moveToThread(self.thread)
        self.save_requested.connect(self.saver.save)
        self.saver.failed.connect(lambda text: self.phase_label.setText(f"Ошибка сохранения: {text}"))
        self.saver.saved.connect(lambda path: self.phase_label.setText(f"Статистика сохранена: {path}"))
        self.thread.start()

        self.start_button.clicked.connect(self.toggle)
        self.reset_button.clicked.connect(self.reset)
        self.skip_button.clicked.connect(self.skip)

        self.show_state()

    def show_state(self):
        self.label.setText(format_time(self.remaining))
        self.phase_label.setText(self.model.phase.capitalize())
        self.start_button.setText("Пауза" if self.running else "Старт")
        self.setWindowTitle(f"{format_time(self.remaining)} — Помодоро")

    def toggle(self):
        self.running = not self.running
        if self.running:
            self.timer.start()
        else:
            self.timer.stop()
        self.show_state()

    def tick(self):
        self.remaining -= 1
        if self.remaining <= 0:
            self.next_phase()
        self.show_state()

    def next_phase(self):
        self.model.finish_phase()
        self.remaining = self.model.phase_seconds()
        self.notify()

    def notify(self):
        # Сообщение о смене фазы показываем в заголовке; лоток подключается снаружи
        self.setWindowTitle(f"Пора: {self.model.phase} — Помодоро")

    def reset(self):
        self.timer.stop()
        self.running = False
        self.remaining = self.model.phase_seconds()
        self.show_state()

    def skip(self):
        self.model.skip()
        self.remaining = self.model.phase_seconds()
        self.show_state()

    def save_stats(self):
        self.save_requested.emit(list(self.model.history))

    def shutdown(self):
        """Вызывается при выходе: отправляем статистику и ждём ответа потока, но не дольше 3 секунд."""
        loop = QEventLoop()
        self.saver.saved.connect(loop.quit)
        self.saver.failed.connect(loop.quit)
        QTimer.singleShot(3000, loop.quit)
        self.save_stats()
        loop.exec()  # интерфейс крутится, пока поток пишет файл
        self.saver.saved.disconnect(loop.quit)
        self.saver.failed.disconnect(loop.quit)
        self.thread.quit()
        self.thread.wait(3000)


def add_tray(window: PomodoroWindow, app: QApplication):
    """Значок в системном лотке. Если лотка нет (например, в песочнице), возвращаем None."""
    if not QSystemTrayIcon.isSystemTrayAvailable():
        return None
    icon = QIcon(app.style().standardIcon(QStyle.SP_MediaPlay))
    tray = QSystemTrayIcon(icon, window)
    menu = QMenu()
    show_action = QAction("Показать", window)
    show_action.triggered.connect(window.show)
    quit_action = QAction("Выход", window)
    quit_action.triggered.connect(app.quit)
    menu.addAction(show_action)
    menu.addAction(quit_action)
    tray.setContextMenu(menu)
    tray.show()
    return tray


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # в лотке программа живёт и без окна
    window = PomodoroWindow()
    window.show()
    tray = add_tray(window, app)
    app.aboutToQuit.connect(window.shutdown)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
