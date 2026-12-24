"""Тесты примера главы 15. Запуск: python -m unittest test_paginate -v"""

import unittest

from paginate import make_db, page, page_count


class PaginateTests(unittest.TestCase):
    def test_pages_do_not_overlap(self):
        c = make_db(120)
        first = [row[0] for row in page(c, 1)]
        second = [row[0] for row in page(c, 2)]
        self.assertEqual(first[0], 1)
        self.assertEqual(second[0], 51)
        self.assertFalse(set(first) & set(second))

    def test_last_page_is_partial(self):
        c = make_db(120)
        self.assertEqual(len(page(c, 3)), 20)

    def test_page_beyond_data_is_empty(self):
        c = make_db(120)
        self.assertEqual(page(c, 10), [])

    def test_page_count_rounds_up(self):
        self.assertEqual(page_count(make_db(120)), 3)
        self.assertEqual(page_count(make_db(100)), 2)
        self.assertEqual(page_count(make_db(0)), 1)

    def test_page_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            page(make_db(10), 0)


if __name__ == "__main__":
    unittest.main()
