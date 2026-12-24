"""Логика таймера Помодоро без Qt: фазы, переходы и статистика. Тестируется отдельно."""

from dataclasses import dataclass, field

WORK = "работа"
SHORT_BREAK = "короткий перерыв"
LONG_BREAK = "длинный перерыв"


@dataclass
class Pomodoro:
    work_minutes: int = 25
    short_minutes: int = 5
    long_minutes: int = 15
    cycle: int = 4  # после стольких помодоро — длинный перерыв
    phase: str = WORK
    done_work: int = 0  # завершённые рабочие интервалы за сегодня
    history: list = field(default_factory=list)

    def phase_seconds(self) -> int:
        minutes = {
            WORK: self.work_minutes,
            SHORT_BREAK: self.short_minutes,
            LONG_BREAK: self.long_minutes,
        }[self.phase]
        return minutes * 60

    def finish_phase(self) -> str:
        """Завершает текущую фазу и возвращает название следующей."""
        if self.phase == WORK:
            self.done_work += 1
            self.history.append(WORK)
            if self.done_work % self.cycle == 0:
                self.phase = LONG_BREAK
            else:
                self.phase = SHORT_BREAK
        else:
            self.history.append(self.phase)
            self.phase = WORK
        return self.phase

    def skip(self) -> str:
        """Пропуск фазы без записи в статистику рабочих интервалов."""
        if self.phase == WORK:
            # Пропущенная работа не засчитывается, но цикл двигается дальше
            self.phase = SHORT_BREAK
        else:
            self.phase = WORK
        return self.phase


def format_time(seconds: int) -> str:
    seconds = max(0, seconds)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"
