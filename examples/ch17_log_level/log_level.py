"""Пример главы 17 (раздел 17.14): уровень журнала из настроек с защитой от опечаток."""

import logging


def level_from_name(name) -> int:
    """'debug' -> logging.DEBUG; неизвестное или пустое значение — INFO.

    Имена атрибутов модуля logging проверяем на то, что это действительно уровень:
    'BASIC_FORMAT' есть в logging, но уровнем не является.
    """
    if not isinstance(name, str) or not name.strip():
        return logging.INFO
    level = getattr(logging, name.strip().upper(), None)
    return level if isinstance(level, int) else logging.INFO
