"""Тесты примера главы 14. Запуск: python -m unittest test_ring_color -v"""

import unittest

from ring_color import ring_color_for

GREEN, YELLOW, RED = "#2e7d32", "#f9a825", "#c62828"


class RingColorTests(unittest.TestCase):
    def test_colors_by_range(self):
        self.assertEqual(ring_color_for(100), GREEN)
        self.assertEqual(ring_color_for(30), YELLOW)
        self.assertEqual(ring_color_for(5), RED)

    def test_boundary_50_is_yellow(self):
        self.assertEqual(ring_color_for(50), YELLOW)
        self.assertEqual(ring_color_for(51), GREEN)

    def test_boundary_20_is_red(self):
        self.assertEqual(ring_color_for(20), RED)
        self.assertEqual(ring_color_for(21), YELLOW)


if __name__ == "__main__":
    unittest.main()
