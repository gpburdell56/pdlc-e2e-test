import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_001_ac1_ac2_lowers_case_and_joins_words(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_text_cleaner_g1_g2_keeps_digits(self):
        self.assertEqual(slugify("3.14"), "3-14")

    def test_text_cleaner_g1_keeps_letters_of_other_scripts(self):
        self.assertEqual(slugify("北京"), "北京")

    def test_001_ac1_keeps_accents_in_lower_case(self):
        self.assertEqual(slugify("CAF\u00c9"), "caf\u00e9")

    def test_text_cleaner_g1_keeps_vowel_signs(self):
        self.assertEqual(slugify("हिन्दी"), "हिन्दी")

    def test_text_cleaner_g1_keeps_superscript_digit(self):
        self.assertEqual(slugify("x²"), "x²")

    def test_text_cleaner_g2_replaces_fraction(self):
        self.assertEqual(slugify("1½ cups"), "1-cups")

    def test_text_cleaner_g2_replaces_underscore(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_text_cleaner_g2_replaces_marks_that_follow_no_letter(self):
        self.assertEqual(slugify("1\ufe0f\u20e3 way"), "1-way")

    def test_text_cleaner_g2_leaves_out_mark_at_start_of_word(self):
        self.assertEqual(slugify("a \u0301b"), "a-b")

    def test_text_cleaner_g2_has_no_hyphen_at_either_end(self):
        self.assertEqual(slugify("  --Hi--  "), "hi")

    def test_text_cleaner_g3_gives_one_slug_for_both_stored_forms(self):
        self.assertEqual(slugify("Caf\u00e9"), "caf\u00e9")
        self.assertEqual(slugify("Cafe\u0301"), "caf\u00e9")

    def test_001_ac1_joins_accent_that_fits_only_the_lower_case_letter(self):
        self.assertEqual(slugify("J\u030c"), "\u01f0")

    def test_text_cleaner_g4_leaves_out_straight_apostrophe(self):
        self.assertEqual(slugify("Don't Stop"), "dont-stop")

    def test_text_cleaner_g4_leaves_out_curly_apostrophe(self):
        self.assertEqual(slugify("Don\u2019t Stop"), "dont-stop")

    def test_001_ac5_rejects_title_with_no_letters_or_digits(self):
        for title, length in (
            ("", 0),
            ("   ", 3),
            ("!?", 2),
            ("'", 1),
            ("½", 1),
            ("™", 1),
            ("\u0301", 1),
            ("#\ufe0f\u20e3", 3),
            ("*" * 120, 120),
        ):
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError,
                    "^No Slug for this Title: it has no letters or digits "
                    rf"\(length in characters: {length}\)$",
                ):
                    slugify(title)

    def test_001_ac8_keeps_title_of_only_digits(self):
        for title in ("2026", "007", "٢٠٢٦"):
            with self.subTest(title=title):
                self.assertEqual(slugify(title), title)

    def test_001_ac9_gives_new_page_instead_of_new(self):
        for title in ("new", "NEW", " New! ", "ne'w", "new " + "a" * 50):
            with self.subTest(title=title):
                self.assertEqual(slugify(title), "new-page")

    def test_001_ac9_keeps_slug_that_only_contains_new(self):
        for title, slug in (
            ("New York", "new-york"),
            ("Brand new", "brand-new"),
            ("News", "news"),
        ):
            with self.subTest(title=title):
                self.assertEqual(slugify(title), slug)

    def test_text_cleaner_g5_keeps_slug_of_50_characters_whole(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_text_cleaner_g5_g2_drops_last_word_of_slug_of_51_characters(self):
        title = "a" * 24 + " " + "b" * 26
        self.assertEqual(slugify(title), "a" * 24)

    def test_text_cleaner_g5_leaves_out_whole_word_with_hyphens_inside(self):
        self.assertEqual(slugify("a" * 40 + " mother-in-law"), "a" * 40)

    def test_text_cleaner_g5_leaves_out_whole_word_with_full_stop_inside(self):
        self.assertEqual(slugify("a" * 47 + " 3.14"), "a" * 47)

    def test_text_cleaner_g5_keeps_whole_word_with_full_stop_inside(self):
        self.assertEqual(slugify("a" * 45 + " 3.14 b"), "a" * 45 + "-3-14")

    def test_text_cleaner_g5_does_not_fill_space_with_later_word(self):
        title = "a" * 40 + " " + "b" * 20 + " c"
        self.assertEqual(slugify(title), "a" * 40)

    def test_text_cleaner_g5_counts_characters_not_bytes(self):
        title = "\u00e9" * 24 + " " + "\u00e9" * 25
        self.assertEqual(slugify(title), "\u00e9" * 24 + "-" + "\u00e9" * 25)

    def test_text_cleaner_g5_counts_vowel_sign_as_a_character(self):
        self.assertEqual(slugify("a" * 48 + " \u0915\u093f"), "a" * 48)

    def test_text_cleaner_g5_does_not_count_apostrophe(self):
        title = "a" * 24 + " " + "b" * 24 + "'s"
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 24 + "s")

    def test_text_cleaner_g5_counts_letter_and_separate_accent_as_one(self):
        title = "a" * 24 + " " + "e\u0301" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "\u00e9" * 25)

    def test_001_ac7_accepts_first_word_of_50_characters(self):
        self.assertEqual(slugify("a" * 50 + " b"), "a" * 50)

    def test_001_ac7_rejects_first_word_that_is_too_long(self):
        for title in (
            "a" * 51,
            "a" * 51 + " b",
            "& " + "a" * 51,
            "-".join(["abcd"] * 11),
        ):
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError,
                    "^title's first word is too long: a slug has at most 50 characters$",
                ):
                    slugify(title)
