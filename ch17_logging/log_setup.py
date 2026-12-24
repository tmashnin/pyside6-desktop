"""Глава 17: журнал программы, перехват необработанных ошибок и сообщений Qt."""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtCore import QtMsgType, qInstallMessageHandler

LOG_NAME = "app.log"
MAX_BYTES = 1_000_000  # 1 МБ на файл
BACKUP_COUNT = 3       # хранить app.log.1 … app.log.3

_FILE_HANDLER_TAG = "pyside6-book-file"

QT_TO_LOGGING = {
    QtMsgType.QtDebugMsg: logging.DEBUG,
    QtMsgType.QtInfoMsg: logging.INFO,
    QtMsgType.QtWarningMsg: logging.WARNING,
    QtMsgType.QtCriticalMsg: logging.ERROR,
    QtMsgType.QtFatalMsg: logging.CRITICAL,
}


def setup_logging(log_dir: Path, level: int = logging.INFO) -> Path:
    """Пишет журнал в файл log_dir/app.log. Повторный вызов не дублирует обработчик.

    Возвращает путь к файлу журнала.
    """
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / LOG_NAME
    root = logging.getLogger()
    root.setLevel(level)

    for handler in root.handlers:
        if getattr(handler, "_tag", None) == _FILE_HANDLER_TAG:
            return Path(handler.baseFilename)

    handler = RotatingFileHandler(path, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT, encoding="utf-8")
    handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s: %(message)s", "%Y-%m-%d %H:%M:%S"
    ))
    handler._tag = _FILE_HANDLER_TAG
    root.addHandler(handler)
    return path


def _log_uncaught(exc_type, exc_value, exc_tb):
    """Записывает необработанную ошибку вместе с трассировкой."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_tb)
        return
    logging.getLogger("crash").critical(
        "Необработанная ошибка", exc_info=(exc_type, exc_value, exc_tb)
    )


def install_excepthook():
    """Перехватывает ошибки, которые иначе потерялись бы, в том числе в слотах Qt."""
    sys.excepthook = _log_uncaught


def qt_message_handler(mode, context, message: str):
    """Переводит сообщения Qt (qDebug, qWarning…) в журнал Python."""
    level = QT_TO_LOGGING.get(mode, logging.WARNING)
    logging.getLogger("qt").log(level, message)


def install_qt_handler():
    """Направляет сообщения Qt в журнал. Вызывайте в начале программы, до основной работы с Qt."""
    qInstallMessageHandler(qt_message_handler)
