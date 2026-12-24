"""Тесты примера главы 6. Запуск: python -m unittest test_natsort -v"""

import unittest

from natsort_key import natural_key


class NaturalKeyTests(unittest.TestCase):
    def test_numbers_sort_as_numbers(self):
        names = ["файл10", "файл2", "файл1"]
        self.assertEqual(sorted(names, key=natural_key), ["файл1", "файл2", "файл10"])

    def test_plain_text_sorts_as_text(self):
        self.assertEqual(sorted(["b", "a", "C"], key=natural_key), ["a", "b", "C"])

    def test_case_is_ignored(self):
        self.assertEqual(natural_key("Файл5"), natural_key("файл5"))


if __name__ == "__main__":
    unittest.main()
