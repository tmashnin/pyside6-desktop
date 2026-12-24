"""Тесты примера главы 8. Запуск: python -m unittest test_countdown -v"""

import unittest

from countdown import Countdown


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class CountdownTests(unittest.TestCase):
    def test_not_started_shows_full_time(self):
        cd = Countdown(25 * 60 * 1000, FakeClock())
        self.assertEqual(cd.remaining_ms(), 25 * 60 * 1000)
        self.assertFalse(cd.finished)

    def test_remaining_follows_clock(self):
        clock = FakeClock()
        cd = Countdown(10_000, clock)
        cd.start()
        clock.now = 3.5
        self.assertEqual(cd.remaining_ms(), 6_500)

    def test_late_wakeup_finishes_at_once(self):
        clock = FakeClock()
        cd = Countdown(10_000, clock)
        cd.start()
        clock.now = 60.0   # компьютер спал минуту
        self.assertEqual(cd.remaining_ms(), 0)
        self.assertTrue(cd.finished)


if __name__ == "__main__":
    unittest.main()
