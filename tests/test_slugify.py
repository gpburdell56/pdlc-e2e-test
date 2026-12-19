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

    def test_ac2_accented_letter_is_folded(self):
        self.assertEqual(slugify("Café"), "cafe")

    def test_ac2_accented_capital_is_folded_and_lowercased(self):
        self.assertEqual(slugify("ÜBER"), "uber")

    def test_ac2_letter_with_no_ascii_form_is_a_separator(self):
        self.assertEqual(slugify("a日b"), "a-b")

    def test_ac2_greek_letter_is_a_separator(self):
        self.assertEqual(slugify("Ωmega"), "mega")

    def test_ac2_superscript_digit_is_a_separator(self):
        self.assertEqual(slugify("x²"), "x")

    def test_ac2_ligature_is_a_separator(self):
        self.assertEqual(slugify("ﬁle"), "le")

    def assert_no_ascii_error(self, title):
        with self.assertRaises(ValueError) as caught:
            slugify(title)
        self.assertIn("no ASCII letters or digits", str(caught.exception))
        self.assertIn(repr(title), str(caught.exception))

    def test_ac3_empty_title_raises(self):
        self.assert_no_ascii_error("")

    def test_ac3_whitespace_only_title_raises(self):
        self.assert_no_ascii_error("   ")

    def test_ac3_punctuation_only_title_raises(self):
        self.assert_no_ascii_error("!?")

    def test_ac3_title_with_no_ascii_form_raises(self):
        self.assert_no_ascii_error("日本")

    def test_ac3_lone_combining_accent_raises(self):
        self.assert_no_ascii_error("\u0301!")

    def test_ac4_slug_of_exactly_50_characters_comes_back_whole(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)
        self.assertEqual(len(slugify(title)), 50)

    def test_ac4_long_title_is_cut_after_last_whole_slug_word(self):
        title = "How to configure the network settings on a Raspberry Pi for remote access"
        self.assertEqual(slugify(title), "how-to-configure-the-network-settings-on-a")

    def test_ac4_slug_word_ending_at_character_50_is_kept_without_hyphen(self):
        title = "a" * 24 + " " + "b" * 25 + " c"
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_ac4_first_slug_word_of_letters_over_50_gives_its_first_50(self):
        self.assertEqual(slugify("X" * 60 + " tail"), "x" * 50)

    def test_ac4_first_slug_word_of_digits_over_50_gives_its_first_50(self):
        self.assertEqual(slugify("1234567890" * 7), "1234567890" * 5)

    def test_ac4_accents_are_folded_before_length_is_measured(self):
        # 50 accented letters decompose to 100 code points, but fold to 50 characters.
        self.assertEqual(slugify("Ü" * 50 + " über"), "u" * 50)
        self.assertEqual(slugify("café " * 10), "-".join(["cafe"] * 10))

    def test_ac4_title_of_thousands_of_characters_gives_at_most_50(self):
        slug = slugify("The quick brown fox jumps over the lazy dog. " * 200)
        self.assertLessEqual(len(slug), 50)
        self.assertEqual(slug, "the-quick-brown-fox-jumps-over-the-lazy-dog-the")
