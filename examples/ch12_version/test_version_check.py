"""Тесты примера главы 12. Запуск: python -m unittest test_version_check -v"""

import unittest

from version_check import is_newer


class VersionTests(unittest.TestCase):
    def test_numbers_compare_as_numbers(self):
        self.assertTrue(is_newer("1.10.0", "1.9.0"))

    def test_same_version_is_not_newer(self):
        self.assertFalse(is_newer("1.0.0", "1.0.0"))

    def test_older_is_not_newer(self):
        self.assertFalse(is_newer("1.0.0", "1.2.0"))

    def test_patch_bump(self):
        self.assertTrue(is_newer("1.0.1", "1.0.0"))


if __name__ == "__main__":
    unittest.main()
