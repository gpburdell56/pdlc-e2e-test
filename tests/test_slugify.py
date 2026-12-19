import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_punctuation_and_space_become_one_hyphen(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_ac1_run_of_spaces_and_hyphens_becomes_one_hyphen(self):
        self.assertEqual(slugify("a  --  b"), "a-b")

    def test_ac1_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("--Hi--"), "hi")

    def test_ac1_digits_are_kept(self):
        self.assertEqual(slugify("2026"), "2026")

    def test_ac1_apostrophe_is_a_separator(self):
        self.assertEqual(slugify("Don't stop"), "don-t-stop")

    def test_ac1_slug_is_returned_unchanged(self):
        self.assertEqual(slugify("hello-world"), "hello-world")
