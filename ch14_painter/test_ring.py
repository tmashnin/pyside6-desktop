import os
import sys
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from ring import RingWidget

app = QApplication.instance() or QApplication(sys.argv)


def make_ring(value=0, size=200):
    ring = RingWidget()
    ring.resize(size, size)
    ring.setValue(value)
    return ring


def pixel_at_top_arc(ring):
    """Точка на кольце сразу справа от верхушки (12 часов), там начинается прогресс."""
    image = ring.grab().toImage()
    # Штрих центрирован на линии rect: верхняя линия кольца лежит на y = inset
    inset = ring.thickness / 2 + 2
    x = int(ring.width() / 2 + 2)
    y = int(inset)
    return QColor(image.pixel(x, y))


class RingTests(unittest.TestCase):
    def test_value_is_clamped(self):
        ring = make_ring()
        ring.setValue(150)
        self.assertEqual(ring.value(), 100)
        ring.setValue(-5)
        self.assertEqual(ring.value(), 0)
        ring.close()

    def test_signal_only_on_change(self):
        ring = make_ring()
        received = []
        ring.valueChanged.connect(received.append)
        ring.setValue(30)
        ring.setValue(30)
        ring.setValue(40)
        self.assertEqual(received, [30, 40])
        ring.close()

    def test_full_ring_is_painted_with_bar_color(self):
        ring = make_ring(100)
        color = pixel_at_top_arc(ring)
        self.assertEqual(color.name(), ring.bar_color.name())
        ring.close()

    def test_empty_ring_shows_track_color(self):
        ring = make_ring(0)
        color = pixel_at_top_arc(ring)
        self.assertEqual(color.name(), ring.track_color.name())
        ring.close()

    def test_size_hint_is_square(self):
        ring = RingWidget()
        hint = ring.sizeHint()
        self.assertEqual(hint.width(), hint.height())
        ring.close()


if __name__ == "__main__":
    unittest.main()
