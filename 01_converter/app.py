"""Конвертер единиц на PySide6: проект 1 книги."""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
)

from units import CATEGORIES, convert, format_result, parse_number


class ConverterWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Конвертер единиц")

        self.category = QComboBox()
        self.category.addItems(CATEGORIES.keys())

        self.source = QComboBox()
        self.target = QComboBox()

        self.value = QLineEdit()
        self.value.setPlaceholderText("Например, 12,5")

        self.result = QLabel("Введите число")
        self.result.setStyleSheet("font-size: 18px;")

        form = QFormLayout()
        form.addRow("Категория:", self.category)
        form.addRow("Из:", self.source)
        form.addRow("В:", self.target)
        form.addRow("Значение:", self.value)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.result)

        # Сигналы: смена категории заполняет списки единиц, остальные меняют результат
        self.category.currentTextChanged.connect(self.fill_units)
        self.source.currentIndexChanged.connect(self.update_result)
        self.target.currentIndexChanged.connect(self.update_result)
        self.value.textChanged.connect(self.update_result)

        self.fill_units(self.category.currentText())

    def fill_units(self, category: str):
        units = list(CATEGORIES[category])
        # blockSignals не даёт срабатывать update_result, пока списки перестраиваются
        self.source.blockSignals(True)
        self.target.blockSignals(True)
        self.source.clear()
        self.target.clear()
        self.source.addItems(units)
        self.target.addItems(units)
        self.target.setCurrentIndex(1 if len(units) > 1 else 0)
        self.source.blockSignals(False)
        self.target.blockSignals(False)
        self.update_result()

    def update_result(self):
        if not self.value.text().strip():
            # Пустое поле — не ошибка, а подсказка
            self.result.setText("Введите число")
            return
        try:
            number = parse_number(self.value.text())
            converted = convert(
                number,
                self.source.currentText(),
                self.target.currentText(),
                self.category.currentText(),
            )
        except ValueError as error:
            self.result.setText(f"Ошибка: {error}")
            return
        self.result.setText(
            f"{format_result(number)} {self.source.currentText()} = "
            f"{format_result(converted)} {self.target.currentText()}"
        )


def main():
    app = QApplication(sys.argv)
    window = ConverterWindow()
    window.resize(420, 260)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
