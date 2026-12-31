import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_001_ac1_ac2_lowers_case_and_joins_words(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_001_ac1_ac2_keeps_digits(self):
        self.assertEqual(slugify("3.14"), "3-14")

    def test_001_ac2_replaces_underscore(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_001_ac2_has_no_hyphen_at_either_end(self):
        self.assertEqual(slugify("  --Hi--  "), "hi")
