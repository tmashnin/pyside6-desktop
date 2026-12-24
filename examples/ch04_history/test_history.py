"""Тесты примера главы 4. Запуск: python -m unittest test_history -v"""

import unittest

from history import Conversion, History


def item(n: int) -> Conversion:
    return Conversion(value=n, source="m", target="ft", result=n * 3.28)


class HistoryTests(unittest.TestCase):
    def test_keeps_only_last_five(self):
        h = History(limit=5)
        for n in range(8):
            h.add(item(n))
        self.assertEqual(len(h), 5)
        self.assertEqual([c.value for c in h.items()], [7, 6, 5, 4, 3])

    def test_newest_first(self):
        h = History()
        h.add(item(1))
        h.add(item(2))
        self.assertEqual(h.items()[0].value, 2)

    def test_empty_history(self):
        self.assertEqual(History().items(), [])


if __name__ == "__main__":
    unittest.main()
