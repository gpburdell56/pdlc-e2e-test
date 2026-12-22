import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_puts_letters_in_lower_case(self):
        self.assertEqual(slugify("Hello"), "hello")

    def test_ac1_keeps_letters_and_digits_in_order(self):
        self.assertEqual(slugify("7Up2Date"), "7up2date")

    def test_ac2_space_becomes_hyphen(self):
        self.assertEqual(slugify("hello big world"), "hello-big-world")

    def test_ac2_punctuation_becomes_hyphen(self):
        self.assertEqual(slugify("either/or"), "either-or")

    def test_ac2_apostrophe_becomes_hyphen(self):
        self.assertEqual(slugify("Don't panic"), "don-t-panic")

    def test_ac2_underscore_becomes_hyphen(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_ac2_run_of_mixed_characters_becomes_one_hyphen(self):
        self.assertEqual(slugify("this -_& that"), "this-that")

    def test_ac2_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("  -- (hello)!\n"), "hello")
