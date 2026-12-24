"""Запускает тесты всех глав и печатает итог.

Использование:  python run_tests.py
Перед запуском установите зависимости: pip install -r requirements.txt

Тесты интерфейса работают без экрана: по умолчанию включён QT_QPA_PLATFORM=offscreen.
Каждая папка с тестами запускается отдельно через pytest, поэтому тесты разных глав
не мешают друг другу (у каждой папки свои модули и свои временные файлы).
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKIP_PARTS = {"__pycache__", ".pytest_cache"}


def test_folders() -> list[Path]:
    folders = {
        path.parent
        for path in ROOT.rglob("test_*.py")
        if not SKIP_PARTS & set(path.parts)
    }
    return sorted(folders)


def main() -> int:
    env = dict(os.environ)
    env.setdefault("QT_QPA_PLATFORM", "offscreen")
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]

    failed = []
    folders = test_folders()
    for folder in folders:
        name = folder.relative_to(ROOT).as_posix()
        result = subprocess.run(command, cwd=folder, env=env, capture_output=True, text=True)
        last_line = result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ""
        status = "OK" if result.returncode == 0 else f"ОШИБКА (код {result.returncode})"
        print(f"{status:<22} {name:<40} {last_line}")
        if result.returncode != 0:
            failed.append((name, result.stdout + result.stderr))

    print()
    print(f"Папок с тестами: {len(folders)}, с ошибками: {len(failed)}")
    for name, output in failed:
        print(f"\n--- {name} ---")
        print("\n".join(output.splitlines()[-30:]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
