"""Надёжное хранение данных в JSON: атомарная запись, версии формата, восстановление.

Без Qt. Используется в главе 13 и подходит для любого проекта на PySide6.
"""

import json
import os
import shutil
import tempfile
from pathlib import Path

FORMAT_VERSION = 2


class FormatTooNewError(ValueError):
    """Файл записан более новой версией программы. Его нельзя читать и перезаписывать."""


def migrate(data: dict) -> dict:
    """Приводит данные старых версий к текущей. Версии 1 не было версии: только список подписок."""
    version = data.get("version", 1)
    if version == 1:
        data = {"version": 2, "items": data.get("items", [])}
        version = 2
    if isinstance(version, int) and version > FORMAT_VERSION:
        raise FormatTooNewError(f"Файл записан более новой версией программы (версия {version}): обновите программу")
    if version != FORMAT_VERSION:
        raise ValueError(f"Неизвестная версия формата: {version}")
    return data


def save_atomic(path: Path, data: dict) -> None:
    """Записывает файл так, что при сбое старая версия остаётся целой.

    Сначала пишем во временный файл в той же папке, затем одной операцией заменяем целевой.
    os.replace атомарна в пределах одного раздела диска, поэтому файл никогда не окажется наполовину записанным.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"version": FORMAT_VERSION, **data}, ensure_ascii=False, indent=2)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())  # данные на диске, а не только в буфере
        os.replace(tmp_name, path)
    except BaseException:
        # При любой ошибке убираем временный файл; целевой файл не трогаем
        if os.path.exists(tmp_name):
            os.remove(tmp_name)
        raise


def load(path: Path, default: dict) -> tuple[dict, str]:
    """Читает данные. Возвращает (данные, статус): 'ok', 'new', 'recovered' или 'newer'.

    Если файл испорчен, его копия сохраняется рядом с суффиксом .broken, а программа продолжает работать
    с default. Так пользователь не теряет данные молча.

    Статус 'newer' означает, что файл записан более новой версией программы. Он не копируется и не меняется.
    Программа в этом случае не должна сохранять данные поверх файла, иначе новые данные будут потеряны.
    """
    path = Path(path)
    if not path.exists():
        return dict(default), "new"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("корень файла должен быть объектом")
        return migrate(raw), "ok"
    except FormatTooNewError:
        # Файл не повреждён, его просто записала новая программа: не копируем и не трогаем
        return dict(default), "newer"
    except (ValueError, OSError):
        broken = path.with_suffix(path.suffix + ".broken")
        shutil.copy2(path, broken)
        return dict(default), "recovered"
