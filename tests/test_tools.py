import unittest
from tools import calculate, convert, text_stats

class ToolsTests(unittest.TestCase):
    def test_stats(self):
        self.assertEqual(text_stats("Hello world\nHi"), "Words: 3\nCharacters: 14\nCharacters without whitespace: 12\nLines: 2")
    def test_calculator(self):
        for expression, expected in [("12 * 5", "60"), ("-4 + 2", "-2"), ("5 - 2", "3"), ("100 / 4", "25"), ("0.1 + 0.2", "0.3")]:
            with self.subTest(expression=expression):
                self.assertEqual(calculate(expression), expected)
    def test_calculator_invalid(self):
        for expression in ["1/0", "2 ** 5", "abc", "1e999 + 2"]:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                calculate(expression)
    def test_conversions(self):
        self.assertEqual(convert("5 km to m"), "5 km = 5000 m")
        self.assertEqual(convert("32 f to c"), "32 f = 0 c")
        self.assertEqual(convert("1 lb to kg"), "1 lb = 0.45359237 kg")
    def test_invalid_conversion(self):
        for expression in ["1 kg to m", "-1 k to c", "abc"]:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                convert(expression)

if __name__ == "__main__":
    unittest.main()
