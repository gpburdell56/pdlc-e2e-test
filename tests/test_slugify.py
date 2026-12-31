import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_001_ac1_ac2_lowers_case_and_joins_words(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_001_ac1_ac2_keeps_digits(self):
        self.assertEqual(slugify("3.14"), "3-14")

    def test_001_ac1_keeps_letters_of_other_scripts(self):
        self.assertEqual(slugify("北京"), "北京")

    def test_001_ac1_keeps_accents_in_lower_case(self):
        self.assertEqual(slugify("CAF\u00c9"), "caf\u00e9")

    def test_001_ac1_keeps_vowel_signs(self):
        self.assertEqual(slugify("हिन्दी"), "हिन्दी")

    def test_001_ac1_keeps_superscript_digit(self):
        self.assertEqual(slugify("x²"), "x²")

    def test_001_ac2_replaces_fraction(self):
        self.assertEqual(slugify("1½ cups"), "1-cups")

    def test_001_ac2_replaces_underscore(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_001_ac2_replaces_marks_that_follow_no_letter(self):
        self.assertEqual(slugify("1\ufe0f\u20e3 way"), "1-way")

    def test_001_ac2_has_no_hyphen_at_either_end(self):
        self.assertEqual(slugify("  --Hi--  "), "hi")

    def test_001_ac3_gives_one_slug_for_both_stored_forms(self):
        self.assertEqual(slugify("Caf\u00e9"), "caf\u00e9")
        self.assertEqual(slugify("Cafe\u0301"), "caf\u00e9")

    def test_001_ac3_joins_accent_that_fits_only_the_lower_case_letter(self):
        self.assertEqual(slugify("J\u030c"), "\u01f0")

    def test_001_ac4_leaves_out_straight_apostrophe(self):
        self.assertEqual(slugify("Don't Stop"), "dont-stop")

    def test_001_ac4_leaves_out_curly_apostrophe(self):
        self.assertEqual(slugify("Don\u2019t Stop"), "dont-stop")

    def test_001_ac5_rejects_title_with_no_letters_or_digits(self):
        for title in ("", "   ", "!?", "'", "½", "™", "\u0301"):
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError, "^title has no letters or digits$"
                ):
                    slugify(title)

    def test_001_ac6_keeps_slug_of_50_characters_whole(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_001_ac6_ac2_drops_last_word_of_slug_of_51_characters(self):
        title = "a" * 24 + " " + "b" * 26
        self.assertEqual(slugify(title), "a" * 24)
