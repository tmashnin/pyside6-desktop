"""Тесты примера главы 16. Запуск: python -m unittest test_check_translations -v"""

import tempfile
import unittest
from pathlib import Path

from check_translations import unfinished_count

SAMPLE = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="en_US">
<context>
    <name>Greeter</name>
    <message>
        <source>Приветствие</source>
        <translation>Greeting</translation>
    </message>
    <message>
        <source>Поздороваться</source>
        <translation type="unfinished"></translation>
    </message>
</context>
</TS>
"""


class UnfinishedTests(unittest.TestCase):
    def test_counts_unfinished_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "app_en.ts"
            path.write_text(SAMPLE, encoding="utf-8")
            self.assertEqual(unfinished_count(path), 1)


if __name__ == "__main__":
    unittest.main()
