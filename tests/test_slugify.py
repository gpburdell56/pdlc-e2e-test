import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_lower_cases_the_title(self):
        self.assertEqual(slugify("Hello"), "hello")

    def test_ac1_space_becomes_one_hyphen(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_ac1_run_of_spaces_and_punctuation_becomes_one_hyphen(self):
        self.assertEqual(slugify("Hello,  -- World!?"), "hello-world")

    def test_ac1_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("  ...Hello World!  "), "hello-world")

    def test_ac1_digits_are_kept(self):
        self.assertEqual(slugify("Top 10 Tips for 2026"), "top-10-tips-for-2026")
