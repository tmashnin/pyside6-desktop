"""Пример главы 5 (разделы 5.8 и 5.10): проверки ввода подписки, которые возвращают понятные сообщения."""

from __future__ import annotations


def validate_price(text: str) -> tuple[float | None, str | None]:
    """Возвращает (цена, None) или (None, сообщение об ошибке)."""
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    if not cleaned:
        return None, "Укажите цену"
    try:
        value = float(cleaned)
    except ValueError:
        return None, "Цена должна быть числом, например 299 или 299,50"
    if value <= 0:
        return None, "Цена должна быть больше нуля"
    return value, None


def validate_name(name: str, existing: list[tuple[int, str]], ignore_id: int | None = None) -> str | None:
    """Возвращает сообщение об ошибке или None. existing — пары (id, название)."""
    wanted = name.strip().casefold()
    if not wanted:
        return "Укажите название"
    for item_id, item_name in existing:
        if item_id != ignore_id and item_name.strip().casefold() == wanted:
            return "Подписка с таким названием уже есть"
    return None
