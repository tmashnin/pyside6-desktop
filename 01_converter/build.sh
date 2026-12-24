#!/usr/bin/env bash
# Сборка выпуска: сначала тесты, потом exe (на Linux — бинарный файл в папке dist/).
set -euo pipefail

cd "$(dirname "$0")"
export QT_QPA_PLATFORM=offscreen

python3 test_units.py
python3 test_gui.py
python3 -m pytest -q test_pytestqt.py

python3 -m PyInstaller --noconfirm --clean --windowed \
    --name Converter \
    --icon assets/icon.ico \
    app.py

# Смоук-проверка: программа должна запуститься и работать, пока её не остановят
set +e
timeout 10 dist/Converter/Converter
code=$?
set -e
if [ "$code" -ne 124 ]; then
    echo "Программа завершилась сразу, код $code" >&2
    exit 1
fi
echo "Сборка готова: dist/Converter/"
