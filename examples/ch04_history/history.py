"""Пример главы 4 (раздел 4.9): история последних переводов без Qt."""

from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Conversion:
    value: float
    source: str
    target: str
    result: float


class History:
    def __init__(self, limit: int = 5):
        self._items: deque[Conversion] = deque(maxlen=limit)

    def add(self, item: Conversion):
        self._items.append(item)

    def items(self) -> list[Conversion]:
        """От новых к старым."""
        return list(reversed(self._items))

    def __len__(self) -> int:
        return len(self._items)
