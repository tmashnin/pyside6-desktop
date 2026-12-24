"""Учёт подписок на PySide6: проект 3 книги (часть 1: формы и валидация)."""

import sys
from datetime import date
from pathlib import Path

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDateEdit,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

import subs

DEFAULT_FILE = Path.home() / "subscriptions.json"


class SubscriptionWindow(QWidget):
    def __init__(self, data_file: Path = DEFAULT_FILE, today: date | None = None):
        super().__init__()
        self.setWindowTitle("Учёт подписок")
        self.data_file = Path(data_file)
        self.today = today or date.today()
        self.items = subs.load(self.data_file)

        self.name = QLineEdit()
        self.name.setPlaceholderText("Например, Кинотеатр")
        self.price = QLineEdit()
        self.price.setPlaceholderText("Например, 299")
        self.period = QComboBox()
        self.period.addItems(subs.PERIODS.keys())
        self.next_payment = QDateEdit()
        self.next_payment.setCalendarPopup(True)
        self.next_payment.setDisplayFormat("dd.MM.yyyy")
        self.next_payment.setDate(QDate(self.today.year, self.today.month, self.today.day))
        self.next_payment.setMinimumDate(QDate(self.today.year, self.today.month, self.today.day))

        self.errors = QLabel("")
        self.errors.setStyleSheet("color: #b00020;")

        self.add_button = QPushButton("Добавить")
        self.delete_button = QPushButton("Удалить выбранное")
        self.list = QListWidget()
        self.total = QLabel()
        self.total.setStyleSheet("font-size: 16px; font-weight: bold;")

        form = QFormLayout()
        form.addRow("Сервис:", self.name)
        form.addRow("Стоимость, ₽:", self.price)
        form.addRow("Период:", self.period)
        form.addRow("Следующий платёж:", self.next_payment)

        buttons = QHBoxLayout()
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.delete_button)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.errors)
        layout.addLayout(buttons)
        layout.addWidget(self.list)
        layout.addWidget(self.total)

        self.add_button.clicked.connect(self.add_subscription)
        self.delete_button.clicked.connect(self.delete_selected)

        self.refresh()

    def qdate_to_date(self) -> date:
        qd = self.next_payment.date()
        return date(qd.year(), qd.month(), qd.day())

    def add_subscription(self):
        sub, errors = subs.validate(
            self.name.text(),
            self.price.text(),
            self.period.currentText(),
            self.qdate_to_date(),
            self.today,
        )
        if errors:
            self.errors.setText("\n".join(errors))
            return
        self.items.append(sub)
        subs.save(self.data_file, self.items)
        self.errors.setText("")
        self.name.clear()
        self.price.clear()
        self.refresh()

    def delete_selected(self):
        row = self.list.currentRow()
        if row < 0:
            self.errors.setText("Сначала выберите подписку в списке")
            return
        del self.items[row]
        subs.save(self.data_file, self.items)
        self.errors.setText("")
        self.refresh()

    def refresh(self):
        self.list.clear()
        for item in self.items:
            self.list.addItem(
                f"{item.name}: {item.price:g} ₽ {item.period}, "
                f"следующий платёж {item.next_payment.strftime('%d.%m.%Y')}"
            )
        self.total.setText(f"Итого в месяц: {subs.total_monthly(self.items):.2f} ₽".replace(".", ","))


def main():
    app = QApplication(sys.argv)
    window = SubscriptionWindow()
    window.resize(560, 520)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
