import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtSql import QSqlDatabase, QSqlQuery

from subs_db import SCHEMA_VERSION, Subscription, SubscriptionDb, SubscriptionModel

app = QCoreApplication.instance() or QCoreApplication(sys.argv)


class DbTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = str(Path(self.folder.name) / "subs.db")
        self.store = SubscriptionDb(self.path)

    def tearDown(self):
        self.store.close()
        self.folder.cleanup()


class CrudTests(DbTestCase):
    def test_add_and_read(self):
        new_id = self.store.add(Subscription(None, "Кинотеатр", 450))
        items = self.store.all()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].id, new_id)
        self.assertEqual(items[0].name, "Кинотеатр")
        self.assertEqual(items[0].currency, "RUB")

    def test_update(self):
        new_id = self.store.add(Subscription(None, "Музыка", 199))
        self.store.update(Subscription(new_id, "Музыка плюс", 299, "RUB"))
        item = self.store.all()[0]
        self.assertEqual((item.name, item.price), ("Музыка плюс", 299.0))

    def test_delete(self):
        new_id = self.store.add(Subscription(None, "Облако", 99))
        self.store.delete(new_id)
        self.assertEqual(self.store.all(), [])

    def test_total_by_currency(self):
        self.store.add(Subscription(None, "А", 100))
        self.store.add(Subscription(None, "Б", 50.5))
        self.store.add(Subscription(None, "В", 10, "USD"))
        self.assertEqual(self.store.total("RUB"), 150.5)
        self.assertEqual(self.store.total("USD"), 10)

    def test_names_are_sorted(self):
        self.store.add(Subscription(None, "Яндекс", 1))
        self.store.add(Subscription(None, "Ашан", 1))
        names = [item.name for item in self.store.all()]
        self.assertEqual(names, ["Ашан", "Яндекс"])


class SafetyTests(DbTestCase):
    def test_check_constraint_rejects_negative_price(self):
        with self.assertRaises(RuntimeError):
            self.store.add(Subscription(None, "Минус", -5))

    def test_quotes_in_name_are_safe(self):
        # Параметры не вставляются в текст запроса: кавычка в имени ничего не ломает
        tricky = "Кафе «Ko'ko» '); DROP TABLE subscriptions; --"
        self.store.add(Subscription(None, tricky, 10))
        self.assertEqual(self.store.all()[0].name, tricky)
        self.assertEqual(len(self.store.all()), 1)


class MigrationTests(DbTestCase):
    def test_version_is_current(self):
        self.assertEqual(self.store.schema_version(), SCHEMA_VERSION)

    def test_reopen_does_not_repeat_migrations(self):
        self.store.add(Subscription(None, "Сохранится", 5))
        self.store.close()
        again = SubscriptionDb(self.path)
        self.assertEqual(again.schema_version(), SCHEMA_VERSION)
        self.assertEqual(len(again.all()), 1)
        again.close()
        self.store = SubscriptionDb(self.path)  # для tearDown

    def test_old_database_gets_currency_column(self):
        # Создаём базу версии 1 вручную, без колонки валюты
        self.store.close()
        Path(self.path).unlink()
        db = QSqlDatabase.addDatabase("QSQLITE", "old-v1")
        db.setDatabaseName(self.path)
        db.open()
        q = QSqlQuery(db)
        q.exec("CREATE TABLE subscriptions (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, price REAL NOT NULL CHECK (price >= 0))")
        q.exec("INSERT INTO subscriptions (name, price) VALUES ('Старая', 300)")
        q.exec("PRAGMA user_version = 1")
        q.finish()
        db.close()
        del q, db
        QSqlDatabase.removeDatabase("old-v1")

        self.store = SubscriptionDb(self.path)
        item = self.store.all()[0]
        self.assertEqual(item.name, "Старая")
        self.assertEqual(item.currency, "RUB")


class ModelTests(DbTestCase):
    def test_model_shows_rows(self):
        self.store.add(Subscription(None, "Ашан", 1))
        self.store.add(Subscription(None, "Яндекс", 2))
        model = SubscriptionModel(self.store)
        self.assertEqual(model.rowCount(), 2)
        self.assertEqual(model.data(model.index(0, 0)), "Ашан")
        self.assertEqual(model.headerData(1, Qt.Horizontal), "Цена")

    def test_reload_after_change(self):
        model = SubscriptionModel(self.store)
        self.assertEqual(model.rowCount(), 0)
        self.store.add(Subscription(None, "Новая", 7))
        model.reload()
        self.assertEqual(model.rowCount(), 1)


if __name__ == "__main__":
    unittest.main()
