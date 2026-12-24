"""Подписки в SQLite через QtSql (глава 15). Без окна: логика хранения и модель таблицы."""

import uuid
from dataclasses import dataclass
from typing import Optional

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtSql import QSqlDatabase, QSqlQuery

SCHEMA_VERSION = 2


@dataclass
class Subscription:
    id: Optional[int]
    name: str
    price: float
    currency: str = "RUB"


class SubscriptionDb:
    def __init__(self, path: str):
        # Имя соединения уникально: два объекта на одном файле не должны смешивать соединения
        self.connection_name = f"subs-{uuid.uuid4().hex}"
        self.db = QSqlDatabase.addDatabase("QSQLITE", self.connection_name)
        self.db.setDatabaseName(path)
        if not self.db.open():
            raise RuntimeError(f"Не открыть базу: {self.db.lastError().text()}")
        self._exec("PRAGMA foreign_keys = ON")
        self.migrate()

    def close(self):
        self.db.close()
        # Соединение удаляем только когда нет живых ссылок на объект базы: иначе Qt выведет предупреждение
        self.db = QSqlDatabase()
        QSqlDatabase.removeDatabase(self.connection_name)

    # --- низкоуровневые помощники ---------------------------------------------------

    def _query(self, sql: str, params: Optional[list] = None) -> QSqlQuery:
        """Готовит запрос с параметрами. Значения передаются отдельно, а не вставляются в текст."""
        query = QSqlQuery(self.db)
        if not query.prepare(sql):
            raise RuntimeError(f"Ошибка SQL: {query.lastError().text()}")
        for value in params or []:
            query.addBindValue(value)
        if not query.exec():
            raise RuntimeError(f"Ошибка запроса: {query.lastError().text()}")
        return query

    def _exec(self, sql: str):
        query = QSqlQuery(self.db)
        if not query.exec(sql):
            raise RuntimeError(f"Ошибка SQL: {query.lastError().text()}")

    # --- миграции -------------------------------------------------------------------

    def schema_version(self) -> int:
        query = self._query("PRAGMA user_version")
        query.next()
        return int(query.value(0))

    def migrate(self):
        """Доводит схему до SCHEMA_VERSION. Каждая миграция выполняется в транзакции."""
        version = self.schema_version()
        steps = [self._migration_1, self._migration_2]
        while version < SCHEMA_VERSION:
            self.db.transaction()
            try:
                steps[version]()
                version += 1
                self._exec(f"PRAGMA user_version = {version}")
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise

    def _migration_1(self):
        self._exec(
            "CREATE TABLE subscriptions ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " name TEXT NOT NULL,"
            " price REAL NOT NULL CHECK (price >= 0))"
        )

    def _migration_2(self):
        # Вторая версия добавляет валюту; у старых записей она становится RUB
        self._exec("ALTER TABLE subscriptions ADD COLUMN currency TEXT NOT NULL DEFAULT 'RUB'")

    # --- операции -------------------------------------------------------------------

    def add(self, item: Subscription) -> int:
        query = self._query(
            "INSERT INTO subscriptions (name, price, currency) VALUES (?, ?, ?)",
            [item.name, item.price, item.currency],
        )
        return int(query.lastInsertId())

    def update(self, item: Subscription):
        self._query(
            "UPDATE subscriptions SET name = ?, price = ?, currency = ? WHERE id = ?",
            [item.name, item.price, item.currency, item.id],
        )

    def delete(self, item_id: int):
        self._query("DELETE FROM subscriptions WHERE id = ?", [item_id])

    def all(self) -> list[Subscription]:
        query = self._query("SELECT id, name, price, currency FROM subscriptions ORDER BY name")
        items = []
        while query.next():
            items.append(Subscription(
                id=int(query.value(0)),
                name=str(query.value(1)),
                price=float(query.value(2)),
                currency=str(query.value(3)),
            ))
        return items

    def total(self, currency: str = "RUB") -> float:
        query = self._query("SELECT COALESCE(SUM(price), 0) FROM subscriptions WHERE currency = ?", [currency])
        query.next()
        return float(query.value(0))


class SubscriptionModel(QAbstractTableModel):
    """Модель таблицы: читает данные из базы и обновляет таблицу при изменении."""

    HEADERS = ["Название", "Цена", "Валюта"]

    def __init__(self, store: SubscriptionDb):
        super().__init__()
        self.store = store
        self.items: list[Subscription] = []
        self.reload()

    def reload(self):
        self.beginResetModel()
        self.items = self.store.all()
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.items)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.HEADERS)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None
        item = self.items[index.row()]
        return [item.name, f"{item.price:g}", item.currency][index.column()]

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.HEADERS[section]
        return None

    def item_at(self, row: int) -> Subscription:
        return self.items[row]
