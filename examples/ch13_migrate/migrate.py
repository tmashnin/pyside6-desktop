"""Пример главы 13 (раздел 13.13): цепочка миграций формата данных."""

FORMAT_VERSION = 3


def migrate_v1_to_v2(data: dict) -> dict:
    items = [{**item, "currency": item.get("currency", "RUB")} for item in data.get("items", [])]
    return {**data, "version": 2, "items": items}


def migrate_v2_to_v3(data: dict) -> dict:
    items = [{**item, "note": item.get("note", "")} for item in data.get("items", [])]
    return {**data, "version": 3, "items": items}


STEPS = {1: migrate_v1_to_v2, 2: migrate_v2_to_v3}


def migrate(data: dict) -> dict:
    """Приводит данные к FORMAT_VERSION. Новее, чем знает программа, — ошибка."""
    version = data.get("version", 1)
    if version > FORMAT_VERSION:
        raise ValueError(f"файл версии {version} новее программы; обновите приложение")
    while version < FORMAT_VERSION:
        data = STEPS[version](data)
        version = data["version"]
    return data
