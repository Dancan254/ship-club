import unittest

from src.text_utils import slugify


class SlugifyTest(unittest.TestCase):
    def test_preserves_alphanumeric_content_and_collapses_separators(self):
        self.assertEqual(slugify("Hello, Ship Club 2!"), "hello-ship-club-2")

    def test_regression_removes_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  Hello, world!  "), "hello-world")

    def test_separator_only_input_becomes_empty(self):
        self.assertEqual(slugify(" --- "), "")

    def test_already_normalized_value_is_unchanged(self):
        self.assertEqual(slugify("ship-club"), "ship-club")


if __name__ == "__main__":
    unittest.main()
