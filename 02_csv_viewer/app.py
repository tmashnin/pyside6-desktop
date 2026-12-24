"""Просмотрщик CSV на PySide6: проект 2 книги (таблица, модель, фильтр, сортировка)."""

import sys
from pathlib import Path

from PySide6.QtCore import QAbstractTableModel, QModelIndex, QSortFilterProxyModel, Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableView,
    QVBoxLayout,
    QWidget,
)

import csvdata


class CsvModel(QAbstractTableModel):
    """Модель хранит данные. Таблица сама спрашивает у неё строки и заголовки."""

    def __init__(self, headers=None, rows=None):
        super().__init__()
        self.headers = list(headers or [])
        self.rows = list(rows or [])

    def set_data(self, headers, rows):
        # beginResetModel и endResetModel сообщают таблице, что все данные сменились
        self.beginResetModel()
        self.headers = list(headers)
        self.rows = list(rows)
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.rows)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        return self.rows[index.row()][index.column()]

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return self.headers[section]
        return str(section + 1)


class NumericAwareProxy(QSortFilterProxyModel):
    """Прокси, который сортирует числа как числа, а не как текст: иначе 250 окажется раньше 79."""

    def lessThan(self, left, right):
        a = csvdata.parse_number(str(left.data() or ""))
        b = csvdata.parse_number(str(right.data() or ""))
        if a is not None and b is not None:
            return a < b
        return str(left.data() or "") < str(right.data() or "")


class CsvWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Просмотрщик CSV")
        self.path: Path | None = None

        self.model = CsvModel()
        # Прокси-модель фильтрует и сортирует, не меняя исходные данные
        self.proxy = NumericAwareProxy()
        self.proxy.setSourceModel(self.model)
        self.proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)
        self.proxy.setFilterKeyColumn(-1)  # искать во всех столбцах

        self.open_button = QPushButton("Открыть CSV…")
        self.save_button = QPushButton("Сохранить видимое…")
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск по всем столбцам")
        self.sum_column = QComboBox()
        self.status = QLabel("Откройте файл")

        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableView.SelectRows)
        self.table.setEditTriggers(QTableView.NoEditTriggers)

        top = QHBoxLayout()
        top.addWidget(self.open_button)
        top.addWidget(self.save_button)

        filters = QHBoxLayout()
        filters.addWidget(self.search, stretch=1)
        filters.addWidget(QLabel("Сумма по столбцу:"))
        filters.addWidget(self.sum_column)

        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addLayout(filters)
        layout.addWidget(self.table)
        layout.addWidget(self.status)

        self.open_button.clicked.connect(self.choose_file)
        self.save_button.clicked.connect(self.save_visible)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self.proxy.rowsInserted.connect(self.update_status)
        self.proxy.rowsRemoved.connect(self.update_status)
        self.proxy.layoutChanged.connect(self.update_status)
        self.sum_column.currentIndexChanged.connect(self.update_status)

    def choose_file(self):
        name, _ = QFileDialog.getOpenFileName(self, "Открыть CSV", "", "CSV (*.csv)")
        if name:
            self.open_path(Path(name))

    def open_path(self, path: Path):
        try:
            headers, rows = csvdata.read_csv(path)
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Не удалось открыть файл", str(error))
            return
        self.path = Path(path)
        self.model.set_data(headers, rows)
        self.sum_column.blockSignals(True)
        self.sum_column.clear()
        self.sum_column.addItems(headers)
        self.sum_column.blockSignals(False)
        self.search.clear()
        self.update_status()

    def visible_rows(self) -> list[list[str]]:
        """Строки в том порядке и в том виде, в каком их видит пользователь."""
        result = []
        for row in range(self.proxy.rowCount()):
            result.append([self.proxy.index(row, col).data() for col in range(self.proxy.columnCount())])
        return result

    def update_status(self):
        total = self.model.rowCount()
        shown = self.proxy.rowCount()
        text = f"Строк: {shown} из {total}"
        if self.sum_column.count() and shown:
            column = self.sum_column.currentIndex()
            total_value = csvdata.column_sum(self.visible_rows(), column)
            text += f". Сумма «{self.sum_column.currentText()}»: {str(round(total_value, 2)).replace('.', ',')}"
        self.status.setText(text)

    def save_visible(self):
        if self.model.rowCount() == 0:
            QMessageBox.information(self, "Нечего сохранять", "Сначала откройте файл")
            return
        name, _ = QFileDialog.getSaveFileName(self, "Сохранить видимые строки", "", "CSV (*.csv)")
        if name:
            csvdata.write_csv(Path(name), self.model.headers, self.visible_rows())


def main():
    app = QApplication(sys.argv)
    window = CsvWindow()
    window.resize(820, 540)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
