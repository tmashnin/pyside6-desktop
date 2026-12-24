import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import store


class SaveAndLoadTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "subs.json"

    def tearDown(self):
        self.folder.cleanup()

    def test_round_trip_with_cyrillic(self):
        store.save_atomic(self.path, {"items": [{"name": "Кинотеатр", "price": 450}]})
        data, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "ok")
        self.assertEqual(data["items"][0]["name"], "Кинотеатр")

    def test_file_has_version_and_utf8(self):
        store.save_atomic(self.path, {"items": []})
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(raw["version"], store.FORMAT_VERSION)

    def test_missing_file_gives_default(self):
        data, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "new")
        self.assertEqual(data, {"items": []})

    def test_no_temp_files_left_after_success(self):
        store.save_atomic(self.path, {"items": []})
        leftovers = [p for p in Path(self.folder.name).iterdir() if p.suffix == ".tmp"]
        self.assertEqual(leftovers, [])

    def test_failed_replace_keeps_old_file(self):
        store.save_atomic(self.path, {"items": [{"name": "старое"}]})
        with mock.patch("store.os.replace", side_effect=OSError("диск пропал")):
            with self.assertRaises(OSError):
                store.save_atomic(self.path, {"items": [{"name": "новое"}]})
        data, status = store.load(self.path, {"items": []})
        self.assertEqual(data["items"][0]["name"], "старое")
        leftovers = [p for p in Path(self.folder.name).iterdir() if p.suffix == ".tmp"]
        self.assertEqual(leftovers, [])


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "subs.json"

    def tearDown(self):
        self.folder.cleanup()

    def test_broken_json_is_copied_and_default_used(self):
        self.path.write_text("{не json", encoding="utf-8")
        data, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "recovered")
        self.assertEqual(data, {"items": []})
        broken = self.path.with_suffix(".json.broken")
        self.assertEqual(broken.read_text(encoding="utf-8"), "{не json")

    def test_root_not_object_is_recovered(self):
        self.path.write_text("[1, 2, 3]", encoding="utf-8")
        _, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "recovered")

    def test_newer_version_is_not_touched(self):
        # Файл из будущей версии программы не повреждён: не копируем и не перезаписываем
        original = json.dumps({"version": 99, "items": [{"name": "важное"}]}, ensure_ascii=False)
        self.path.write_text(original, encoding="utf-8")
        data, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "newer")
        self.assertEqual(data, {"items": []})
        self.assertEqual(self.path.read_text(encoding="utf-8"), original)
        self.assertFalse(self.path.with_suffix(".json.broken").exists())

    def test_unknown_version_type_is_recovered(self):
        self.path.write_text(json.dumps({"version": "два", "items": []}), encoding="utf-8")
        _, status = store.load(self.path, {"items": []})
        self.assertEqual(status, "recovered")


class MigrationTests(unittest.TestCase):
    def test_version_one_becomes_two(self):
        old = {"items": [{"name": "Музыка"}]}
        new = store.migrate(old)
        self.assertEqual(new["version"], 2)
        self.assertEqual(new["items"][0]["name"], "Музыка")

    def test_current_version_unchanged(self):
        current = {"version": 2, "items": []}
        self.assertEqual(store.migrate(current), current)


if __name__ == "__main__":
    unittest.main()
