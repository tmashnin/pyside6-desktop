"""Тесты резервных копий (глава 13, раздел 13.7).

Запуск: python -m unittest test_backups -v
"""

import tempfile
import unittest
from pathlib import Path

from backups import backup_file


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "subs.json"

    def tearDown(self):
        self.folder.cleanup()

    def test_missing_file_gives_no_backup(self):
        self.assertIsNone(backup_file(self.path))
        self.assertFalse((self.path.parent / "backups").exists())

    def test_copy_has_same_content(self):
        self.path.write_text('{"a": 1}', encoding="utf-8")
        copy = backup_file(self.path)
        self.assertIsNotNone(copy)
        self.assertEqual(copy.read_text(encoding="utf-8"), '{"a": 1}')
        self.assertEqual(copy.suffix, ".json")

    def test_keeps_only_last_copies(self):
        self.path.write_text("x", encoding="utf-8")
        for i in range(7):
            self.path.write_text(str(i), encoding="utf-8")
            backup_file(self.path, keep=3)
        copies = list((self.path.parent / "backups").glob("subs-*.json"))
        self.assertEqual(len(copies), 3)
        newest = max(copies)
        # самая новая копия сделана после записи "6": она содержит то значение, которое было в файле
        self.assertEqual(newest.read_text(encoding="utf-8"), "6")


if __name__ == "__main__":
    unittest.main()
