"""Тесты примера главы 17. Запуск: python -m unittest test_log_level -v"""

import logging
import unittest

from log_level import level_from_name


class LogLevelTests(unittest.TestCase):
    def test_names_map_to_levels(self):
        self.assertEqual(level_from_name("debug"), logging.DEBUG)
        self.assertEqual(level_from_name(" WARNING "), logging.WARNING)

    def test_typo_falls_back_to_info(self):
        self.assertEqual(level_from_name("dbug"), logging.INFO)

    def test_non_level_names_fall_back_to_info(self):
        self.assertEqual(level_from_name("BASIC_FORMAT"), logging.INFO)
        self.assertEqual(level_from_name("getLogger"), logging.INFO)

    def test_empty_or_missing_falls_back_to_info(self):
        self.assertEqual(level_from_name(""), logging.INFO)
        self.assertEqual(level_from_name(None), logging.INFO)


if __name__ == "__main__":
    unittest.main()
