import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_lowercases_and_joins_words_with_hyphen(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_ac1_collapses_runs_of_separators_to_one_hyphen(self):
        self.assertEqual(slugify("a   b,.;c__d--e - _f"), "a-b-c-d-e-f")

    def test_ac1_strips_leading_and_trailing_separators(self):
        self.assertEqual(slugify("  --Hello World?!  "), "hello-world")

    def test_ac1_keeps_digits(self):
        self.assertEqual(slugify("2024"), "2024")

    def test_ac1_keeps_digits_and_letters_in_order(self):
        self.assertEqual(slugify("Top 10 Tips for 2024"), "top-10-tips-for-2024")

    def test_ac1_slug_comes_back_unchanged(self):
        self.assertEqual(slugify("already-a-slug-42"), "already-a-slug-42")

    def test_ac2_folds_accented_letters(self):
        self.assertEqual(slugify("Café Déjà Vu"), "cafe-deja-vu")

    def test_ac2_folds_uppercase_accented_letters_to_lower_case(self):
        self.assertEqual(slugify("Ångström"), "angstrom")

    def test_ac2_leaves_out_characters_with_no_ascii_form(self):
        self.assertEqual(slugify("Tokyo 東京"), "tokyo")

    def test_ac2_leaves_out_letters_unicode_does_not_split(self):
        self.assertEqual(slugify("Straße"), "strae")
        self.assertEqual(slugify("Ørsted"), "rsted")

    def test_ac3_drops_straight_apostrophe(self):
        self.assertEqual(slugify("Don't Panic"), "dont-panic")

    def test_ac3_drops_curly_apostrophe(self):
        self.assertEqual(slugify("Don’t Panic"), "dont-panic")

    def assert_no_slug(self, title):
        with self.assertRaises(ValueError) as caught:
            slugify(title)
        self.assertEqual(
            str(caught.exception),
            "Title has no ASCII letters or digits to make a slug from",
        )

    def test_ac4_empty_title_raises_value_error(self):
        self.assert_no_slug("")

    def test_ac4_whitespace_only_title_raises_value_error(self):
        self.assert_no_slug("   ")

    def test_ac4_punctuation_only_title_raises_value_error(self):
        self.assert_no_slug("!!!")

    def test_ac4_dash_only_title_raises_value_error(self):
        self.assert_no_slug("—")

    def test_ac4_title_with_no_ascii_form_raises_value_error(self):
        self.assert_no_slug("日本語")

    def test_ac4_apostrophes_only_title_raises_value_error(self):
        self.assert_no_slug("'’")
