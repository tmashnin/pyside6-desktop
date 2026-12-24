"""Тесты окна через pytest-qt. Запуск: QT_QPA_PLATFORM=offscreen pytest -q test_pytestqt.py"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt

from app import ConverterWindow


@pytest.fixture
def window(qtbot):
    # qtbot сам создаёт QApplication и закрывает окно после теста
    win = ConverterWindow()
    qtbot.addWidget(win)
    return win


def test_initial_text(window):
    assert window.result.text() == "Введите число"


def test_typing_updates_result(qtbot, window):
    window.category.setCurrentText("Длина")
    window.source.setCurrentText("км")
    window.target.setCurrentText("м")
    qtbot.keyClicks(window.value, "2")
    assert window.result.text() == "2 км = 2000 м"


def test_comma_is_accepted(qtbot, window):
    window.category.setCurrentText("Масса")
    window.source.setCurrentText("кг")
    window.target.setCurrentText("г")
    window.value.setText("1,5")
    assert window.result.text() == "1,5 кг = 1500 г"


def test_category_change_refills_units(qtbot, window):
    window.category.setCurrentText("Масса")
    units = [window.source.itemText(i) for i in range(window.source.count())]
    assert "кг" in units
    assert "км" not in units


def test_signal_emitted_on_category_change(qtbot, window):
    # waitSignal ждёт сигнала и падает, если он не пришёл за отведённое время
    with qtbot.waitSignal(window.category.currentTextChanged, timeout=1000) as blocker:
        window.category.setCurrentText("Масса")
    assert blocker.args == ["Масса"]


def test_wait_until_condition(qtbot, window):
    window.value.setText("5")
    # waitUntil ждёт, пока условие станет истинным, не более одной секунды
    qtbot.waitUntil(lambda: window.result.text() != "Введите число", timeout=1000)


@pytest.mark.parametrize(
    ("category", "source", "target", "text", "expected"),
    [
        ("Длина", "фут", "дюйм", "1", "1 фут = 12 дюйм"),
        ("Масса", "фунт", "унция", "1", "1 фунт = 16 унция"),
        ("Длина", "мм", "км", "1000000", "1000000 мм = 1 км"),
    ],
)
def test_known_conversions(qtbot, window, category, source, target, text, expected):
    window.category.setCurrentText(category)
    window.source.setCurrentText(source)
    window.target.setCurrentText(target)
    window.value.setText(text)
    assert window.result.text() == expected


def test_bad_text_shows_error(qtbot, window):
    window.value.setText("abc")
    assert window.result.text().startswith("Ошибка")


def test_keyboard_changes_category(qtbot, window):
    # Стрелка вниз в открытом на клавиатуре списке выбирает следующую категорию
    window.category.setFocus()
    qtbot.keyClick(window.category, Qt.Key_Down)
    assert window.category.currentText() == "Масса"
