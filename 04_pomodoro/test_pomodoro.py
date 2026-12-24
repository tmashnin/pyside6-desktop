import unittest

from pomodoro import LONG_BREAK, SHORT_BREAK, WORK, Pomodoro, format_time


class PomodoroTests(unittest.TestCase):
    def test_starts_with_work(self):
        self.assertEqual(Pomodoro().phase, WORK)

    def test_work_then_short_break(self):
        p = Pomodoro()
        self.assertEqual(p.finish_phase(), SHORT_BREAK)
        self.assertEqual(p.done_work, 1)

    def test_fourth_work_gives_long_break(self):
        p = Pomodoro()
        for _ in range(3):
            p.finish_phase()  # работа
            p.finish_phase()  # короткий перерыв
        self.assertEqual(p.finish_phase(), LONG_BREAK)
        self.assertEqual(p.done_work, 4)

    def test_break_returns_to_work(self):
        p = Pomodoro()
        p.finish_phase()
        self.assertEqual(p.finish_phase(), WORK)

    def test_skip_work_not_counted(self):
        p = Pomodoro()
        self.assertEqual(p.skip(), SHORT_BREAK)
        self.assertEqual(p.done_work, 0)

    def test_phase_seconds(self):
        p = Pomodoro()
        self.assertEqual(p.phase_seconds(), 25 * 60)
        p.finish_phase()
        self.assertEqual(p.phase_seconds(), 5 * 60)

    def test_format_time(self):
        self.assertEqual(format_time(1500), "25:00")
        self.assertEqual(format_time(61), "01:01")
        self.assertEqual(format_time(-5), "00:00")


if __name__ == "__main__":
    unittest.main()
