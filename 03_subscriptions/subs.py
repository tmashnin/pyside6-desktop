"""Логика учёта подписок. Без Qt: проверяется обычными тестами."""

import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

PERIODS = {"ежемесячно": 1, "ежегодно": 12}


@dataclass
class Subscription:
    name: str
    price: float
    period: str
    next_payment: date

    @property
    def monthly_cost(self) -> float:
        """Стоимость в месяц: годовая подписка делится на 12."""
        return self.price / PERIODS[self.period]


def parse_price(text: str) -> float:
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    if not cleaned:
        raise ValueError("Укажите стоимость")
    try:
        value = float(cleaned)
    except ValueError:
        raise ValueError("Стоимость должна быть числом") from None
    if value <= 0:
        raise ValueError("Стоимость должна быть больше нуля")
    return value


def validate(name: str, price_text: str, period: str, next_payment: date, today: date) -> tuple[Subscription | None, list[str]]:
    """Проверяет все поля сразу и возвращает либо подписку, либо список ошибок."""
    errors = []
    name = name.strip()
    if not name:
        errors.append("Укажите название сервиса")
    price = None
    try:
        price = parse_price(price_text)
    except ValueError as error:
        errors.append(str(error))
    if period not in PERIODS:
        errors.append("Выберите период оплаты")
    if next_payment < today:
        errors.append("Дата следующего платежа не может быть в прошлом")
    if errors:
        return None, errors
    return Subscription(name, price, period, next_payment), []


def total_monthly(subscriptions: list[Subscription]) -> float:
    return sum(item.monthly_cost for item in subscriptions)


def save(path: Path, subscriptions: list[Subscription]) -> None:
    data = [{**asdict(item), "next_payment": item.next_payment.isoformat()} for item in subscriptions]
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load(path: Path) -> list[Subscription]:
    path = Path(path)
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [
        Subscription(item["name"], float(item["price"]), item["period"], date.fromisoformat(item["next_payment"]))
        for item in raw
    ]
