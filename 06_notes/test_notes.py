import tempfile
import unittest
from pathlib import Path

from notes import find_all, read_note, word_count, write_note


class WordCountTests(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(word_count("Купить молоко и хлеб"), 4)

    def test_punctuation_not_counted(self):
        self.assertEqual(word_count("Да, нет... ок!"), 3)

    def test_hyphenated_word_is_one(self):
        self.assertEqual(word_count("кто-то пришёл"), 2)

    def test_empty(self):
        self.assertEqual(word_count(""), 0)


class FindTests(unittest.TestCase):
    def test_all_occurrences(self):
        self.assertEqual(find_all("кот и кот", "кот"), [0, 6])

    def test_case_insensitive(self):
        self.assertEqual(find_all("Python и PYTHON", "python"), [0, 9])

    def test_empty_query_finds_nothing(self):
        self.assertEqual(find_all("текст", ""), [])

    def test_no_overlap_counting(self):
        self.assertEqual(find_all("аааа", "аа"), [0, 2])


class FileTests(unittest.TestCase):
    def test_round_trip_cyrillic(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "n.txt"
            write_note(path, "Привет, мир\nвторая строка")
            self.assertEqual(read_note(path), "Привет, мир\nвторая строка")


if __name__ == "__main__":
    unittest.main()
