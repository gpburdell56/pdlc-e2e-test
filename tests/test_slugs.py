import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_title_becomes_slug(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_ac1_collapses_separator_runs(self):
        self.assertEqual(slugify("a -- b!!"), "a-b")

    def test_ac1_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("  --Hi--  "), "hi")

    def test_ac1_apostrophe_separates(self):
        self.assertEqual(slugify("Don't Panic"), "don-t-panic")

    def test_ac1_underscore_separates(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_ac1_digits_only(self):
        self.assertEqual(slugify("2024"), "2024")

    def test_ac1_existing_slug_unchanged(self):
        self.assertEqual(slugify("already-a-slug"), "already-a-slug")

    def test_ac4_rejects_empty_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits"):
            slugify("")

    def test_ac4_rejects_whitespace_only_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits"):
            slugify("   ")

    def test_ac4_rejects_punctuation_only_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits"):
            slugify("!!!")
