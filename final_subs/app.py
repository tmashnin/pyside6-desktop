"""Итоговый проект глав 13–17: учёт подписок.

- данные подписок хранятся в SQLite (глава 15);
- настройки (лимит, язык) — в JSON с атомарной записью и копиями (глава 13);
- кольцо показывает долю бюджета, нарисовано через QPainter (глава 14);
- иконка из ресурсов, интерфейс переводится, язык переключается в меню (глава 16);
- журнал пишется в файл, ошибки не теряются (глава 17).
"""

import logging
import sys
from pathlib import Path

from PySide6.QtCore import QTranslator
from PySide6.QtGui import QAction, QActionGroup, QIcon
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QTableView, QVBoxLayout, QWidget,
)

import resources_rc  # noqa: F401 — регистрирует ресурсы (иконка :/icons/star.svg)
from budget import load_settings, parse_price, save_settings, spent_percent
from log_setup import install_excepthook, install_qt_handler, setup_logging
from ring import RingWidget
from subs_db import Subscription, SubscriptionDb, SubscriptionModel

HERE = Path(__file__).resolve().parent
TRANSLATIONS = HERE / "translations"
log = logging.getLogger("subs")
CURRENCIES = ["RUB", "USD", "EUR"]


def load_language(app: QApplication, code: str) -> QTranslator | None:
    """Ставит перевод subs_<code>.qm. Возвращает переводчик или None, если перевода нет."""
    translator = QTranslator(app)
    if code != "ru" and translator.load(f"subs_{code}", str(TRANSLATIONS)):
        app.installTranslator(translator)
        return translator
    return None


class MainWindow(QMainWindow):
    def __init__(self, data_dir: Path):
        super().__init__()
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.settings_path = self.data_dir / "settings.json"
        self.settings, self.settings_status = load_settings(self.settings_path)
        self.db = SubscriptionDb(str(self.data_dir / "subs.db"))
        self.model = SubscriptionModel(self.db)
        self.translator: QTranslator | None = None
        self._build_ui()
        self.setWindowIcon(QIcon(":/icons/star.svg"))
        self.language_actions: dict[str, QAction] = {}
        self._build_menu()
        self.update_ring()
        self.set_language(self.settings["language"], save=False)
        log.info("Окно открыто, данных: %d", self.model.rowCount())

    # --- интерфейс -------------------------------------------------------------

    def _build_ui(self):
        central = QWidget()
        root = QVBoxLayout(central)

        form = QHBoxLayout()
        self.name_edit = QLineEdit()
        self.price_edit = QLineEdit()
        self.currency_box = QComboBox()
        self.currency_box.addItems(CURRENCIES)
        self.add_button = QPushButton()
        self.delete_button = QPushButton()
        for widget in (self.name_edit, self.price_edit, self.currency_box, self.add_button):
            form.addWidget(widget)
        root.addLayout(form)

        self.table = QTableView()
        self.table.setModel(self.model)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        root.addWidget(self.table, stretch=1)

        bottom = QHBoxLayout()
        self.ring = RingWidget()
        self.ring.setFixedSize(160, 160)
        self.limit_label = QLabel()
        bottom.addWidget(self.ring)
        bottom.addWidget(self.limit_label, stretch=1)
        bottom.addWidget(self.delete_button)
        root.addLayout(bottom)

        self.setCentralWidget(central)
        self.add_button.clicked.connect(self.on_add_clicked)
        self.delete_button.clicked.connect(self.on_delete_clicked)

    def _build_menu(self):
        self.lang_menu = self.menuBar().addMenu("")
        group = QActionGroup(self)
        for code, label in [("ru", "Русский"), ("en", "English")]:
            action = QAction(label, self, checkable=True)
            action.triggered.connect(lambda checked=False, c=code: self.set_language(c))
            group.addAction(action)
            self.lang_menu.addAction(action)
            self.language_actions[code] = action

    # --- действия ----------------------------------------------------------------

    def add_subscription(self, name: str, price_text: str, currency: str) -> str | None:
        """Добавляет подписку. Возвращает текст ошибки или None при успехе."""
        name = name.strip()
        if not name:
            return self.tr("Укажите название")
        price = parse_price(price_text)
        if price is None:
            return self.tr("Цена должна быть числом больше нуля")
        self.db.add(Subscription(None, name, price, currency))
        self.model.reload()
        self.update_ring()
        log.info("Добавлена подписка: %s, %.2f %s", name, price, currency)
        return None

    def delete_row(self, row: int):
        item = self.model.item_at(row)
        self.db.delete(item.id)
        self.model.reload()
        self.update_ring()
        log.info("Удалена подписка: %s", item.name)

    def total_rub(self) -> float:
        # Кольцо считает только рубли: суммы в других валютах не пересчитываются
        return self.db.total("RUB")

    def update_ring(self):
        total = self.total_rub()
        limit = float(self.settings["limit"])
        self.ring.setValue(spent_percent(total, limit))
        self.limit_label.setText(self.tr("Потрачено {0:.0f} из {1:.0f} ₽").format(total, limit))

    # --- обработчики кнопок ------------------------------------------------------

    def on_add_clicked(self):
        error = self.add_subscription(self.name_edit.text(), self.price_edit.text(),
                                      self.currency_box.currentText())
        if error:
            QMessageBox.warning(self, self.tr("Подписки"), error)
            return
        self.name_edit.clear()
        self.price_edit.clear()

    def on_delete_clicked(self):
        rows = self.table.selectionModel().selectedRows()
        if rows:
            self.delete_row(rows[0].row())

    # --- язык --------------------------------------------------------------------

    def set_language(self, code: str, save: bool = True):
        app = QApplication.instance()
        if self.translator is not None:
            app.removeTranslator(self.translator)
            self.translator = None
        self.translator = load_language(app, code)
        self.language_actions[code].setChecked(True)
        self.retranslate()
        # Файл записан более новой версией программы: не перезаписываем его старыми настройками
        if save and self.settings_status != "newer":
            self.settings["language"] = code
            save_settings(self.settings_path, self.settings)

    def retranslate(self):
        self.setWindowTitle(self.tr("Подписки"))
        self.name_edit.setPlaceholderText(self.tr("Название"))
        self.price_edit.setPlaceholderText(self.tr("Цена"))
        self.add_button.setText(self.tr("Добавить"))
        self.delete_button.setText(self.tr("Удалить выбранную"))
        self.lang_menu.setTitle(self.tr("Язык"))
        self.language_actions["ru"].setText("Русский")
        self.language_actions["en"].setText("English")
        self.update_ring()

    def closeEvent(self, event):
        # Переводчик стоит в приложении, а не в окне: снимаем его, иначе он останется после закрытия окна
        if self.translator is not None:
            QApplication.instance().removeTranslator(self.translator)
            self.translator = None
        self.db.close()
        super().closeEvent(event)


def main():
    data_dir = Path.home() / ".subs-final"
    setup_logging(data_dir / "logs")
    install_excepthook()
    install_qt_handler()
    app = QApplication(sys.argv)
    app.setApplicationName("Подписки")
    window = MainWindow(data_dir)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
