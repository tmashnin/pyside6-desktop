import unittest

from units import convert, format_result, parse_number


class ConvertTests(unittest.TestCase):
    def test_km_to_m(self):
        self.assertAlmostEqual(convert(2, "км", "м", "Длина"), 2000.0)

    def test_foot_to_cm(self):
        self.assertAlmostEqual(convert(1, "фут", "см", "Длина"), 30.48)

    def test_pound_to_kg(self):
        self.assertAlmostEqual(convert(10, "фунт", "кг", "Масса"), 4.5359237)

    def test_same_unit(self):
        self.assertEqual(convert(5, "м", "м", "Длина"), 5)

    def test_unknown_unit_rejected(self):
        with self.assertRaises(ValueError):
            convert(1, "парсек", "м", "Длина")

    def test_unknown_category_rejected(self):
        with self.assertRaises(KeyError):
            convert(1, "м", "м", "Скорость")


class ParseTests(unittest.TestCase):
    def test_comma_decimal(self):
        self.assertEqual(parse_number("12,5"), 12.5)

    def test_spaces_inside_number(self):
        self.assertEqual(parse_number(" 1 000 "), 1000.0)

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            parse_number("   ")

    def test_text_rejected(self):
        with self.assertRaises(ValueError):
            parse_number("abc")


class FormatTests(unittest.TestCase):
    def test_no_trailing_zeros(self):
        self.assertEqual(format_result(2.5), "2,5")

    def test_integer_has_no_comma(self):
        self.assertEqual(format_result(2000.0), "2000")

    def test_large_numbers_not_scientific(self):
        self.assertEqual(format_result(1000000.0), "1000000")
        self.assertEqual(format_result(1234567.5), "1234567,5")

    def test_small_value_uses_exponent(self):
        self.assertEqual(format_result(0.0000254), "2,54e-05")


if __name__ == "__main__":
    unittest.main()
