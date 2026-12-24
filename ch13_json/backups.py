"""Глава 13 (раздел 13.7): резервные копии файла данных перед записью."""

import shutil
from datetime import datetime
from pathlib import Path


def backup_file(path: Path, keep: int = 5) -> Path | None:
    """Копирует path в папку backups/ рядом с ним и оставляет последние keep копий.

    Если файла ещё нет, ничего не делает и возвращает None.
    """
    if not path.exists():
        return None
    folder = path.parent / "backups"
    folder.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    target = folder / f"{path.stem}-{stamp}{path.suffix}"
    shutil.copy2(path, target)
    copies = sorted(folder.glob(f"{path.stem}-*{path.suffix}"))
    for old in copies[:-keep] if keep > 0 else copies:
        old.unlink()
    return target
