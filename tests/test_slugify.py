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

    def assert_no_slug(self, title, **kwargs):
        with self.assertRaises(ValueError) as caught:
            slugify(title, **kwargs)
        self.assertEqual(
            str(caught.exception),
            "Title has no ASCII letters or digits to make a slug from: " + repr(title),
        )

    def test_ac4_message_shows_title_as_in_spec_example(self):
        with self.assertRaises(ValueError) as caught:
            slugify("!!!")
        self.assertEqual(
            str(caught.exception),
            "Title has no ASCII letters or digits to make a slug from: '!!!'",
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

    def test_ac4_unusable_title_with_max_length_raises_value_error(self):
        self.assert_no_slug("!!!", max_length=1)
        self.assert_no_slug("日本語", max_length=50)

    def test_ac5_slug_under_max_length_is_unchanged(self):
        self.assertEqual(slugify("Hello, World!", max_length=20), "hello-world")

    def test_ac5_slug_exactly_at_max_length_is_unchanged(self):
        self.assertEqual(slugify("Hello, World!", max_length=11), "hello-world")

    def test_ac5_d4_long_slug_without_max_length_is_not_capped(self):
        title = " ".join(["word"] * 40)
        self.assertEqual(slugify(title), "-".join(["word"] * 40))

    def test_ac5_cut_inside_a_group_drops_that_group(self):
        self.assertEqual(
            slugify("A Very Long Title About Slugs", max_length=12), "a-very-long"
        )

    def test_ac5_cut_right_after_a_group_drops_only_the_hyphen(self):
        self.assertEqual(slugify("hello world", max_length=5), "hello")

    def test_ac5_keeps_several_whole_groups_ending_at_the_limit(self):
        self.assertEqual(slugify("A Very Long Title", max_length=11), "a-very-long")

    def test_ac6_first_group_longer_than_max_length_is_cut(self):
        self.assertEqual(
            slugify("Supercalifragilistic day", max_length=5), "super"
        )

    def test_ac6_max_length_1_keeps_first_character(self):
        self.assertEqual(slugify("Hello World", max_length=1), "h")

    def assert_bad_max_length(self, title, max_length):
        with self.assertRaises(ValueError) as caught:
            slugify(title, max_length=max_length)
        self.assertEqual(str(caught.exception), "max_length must be 1 or more")

    def test_ac7_max_length_0_raises_value_error(self):
        self.assert_bad_max_length("Hello World", 0)

    def test_ac7_negative_max_length_raises_value_error(self):
        self.assert_bad_max_length("Hello World", -5)

    def test_ac7_max_length_checked_before_title(self):
        self.assert_bad_max_length("!!!", 0)
