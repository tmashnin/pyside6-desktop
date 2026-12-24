"""Логика конвертера. Не зависит от Qt, поэтому проверяется обычными тестами."""

# Коэффициенты перевода в базовую единицу (метр, килограмм).
LENGTH = {
    "мм": 0.001,
    "см": 0.01,
    "м": 1.0,
    "км": 1000.0,
    "дюйм": 0.0254,
    "фут": 0.3048,
    "миля": 1609.344,
}

MASS = {
    "г": 0.001,
    "кг": 1.0,
    "т": 1000.0,
    "фунт": 0.45359237,
    "унция": 0.028349523125,
}

CATEGORIES = {
    "Длина": LENGTH,
    "Масса": MASS,
}


def convert(value: float, source: str, target: str, category: str) -> float:
    """Переводит value из единицы source в единицу target внутри одной категории."""
    units = CATEGORIES[category]
    if source not in units or target not in units:
        raise ValueError(f"Неизвестная единица: {source} или {target}")
    base = value * units[source]
    return base / units[target]


def parse_number(text: str) -> float:
    """Превращает текст поля в число. Принимает запятую и пробелы внутри числа."""
    cleaned = text.strip().replace(" ", "").replace(",", ".")
    if not cleaned:
        raise ValueError("Введите число")
    return float(cleaned)


def format_result(value: float) -> str:
    """Выводит результат с разумным числом знаков, без лишних нулей."""
    # Научная запись только для очень малых чисел: большие числа выводим обычными цифрами
    if abs(value) < 1e-3:
        text = f"{value:.6g}"
    else:
        text = f"{value:.4f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")
