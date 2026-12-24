"""Пример главы 8 (раздел 8.12): отсчёт, который сверяется с часами, а не со счётом тиков."""

from typing import Callable


class Countdown:
    def __init__(self, total_ms: int, clock: Callable[[], float]):
        self.total_ms = total_ms
        self._clock = clock          # функция, возвращающая секунды (например, time.monotonic)
        self._started: float | None = None

    def start(self):
        self._started = self._clock()

    def remaining_ms(self) -> int:
        if self._started is None:
            return self.total_ms
        elapsed_ms = int((self._clock() - self._started) * 1000)
        return max(0, self.total_ms - elapsed_ms)

    @property
    def finished(self) -> bool:
        return self._started is not None and self.remaining_ms() == 0
