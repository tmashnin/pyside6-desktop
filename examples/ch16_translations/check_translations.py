"""Пример главы 16 (раздел 16.13): сколько строк в файле перевода ещё не переведено."""

import xml.etree.ElementTree as ET
from pathlib import Path


def unfinished_count(ts_path: Path) -> int:
    root = ET.parse(ts_path).getroot()
    count = 0
    for msg in root.iter("message"):
        translation = msg.find("translation")
        if translation is not None and translation.get("type") == "unfinished":
            count += 1
    return count
