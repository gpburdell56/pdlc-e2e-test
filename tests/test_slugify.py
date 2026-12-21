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

    def test_ac2_accented_letter_as_one_character_is_kept(self):
        self.assertEqual(slugify("Caf\u00c9 Noir"), "caf\u00e9-noir")

    def test_ac2_base_letter_plus_combining_accent_gives_same_slug(self):
        self.assertEqual(slugify("Cafe\u0301 Noir"), "caf\u00e9-noir")

    def test_ac2_devanagari_vowel_signs_stay_in_one_group(self):
        self.assertEqual(slugify("\u0939\u093f\u0902\u0926\u0940"), "\u0939\u093f\u0902\u0926\u0940")

    def test_ac2_mark_from_lower_case_stays_with_its_letter(self):
        self.assertEqual(slugify("\u0130stanbul"), "i\u0307stanbul")

    def test_ac2_script_without_case_is_kept(self):
        self.assertEqual(slugify("\u65e5\u672c \u6587\u5316"), "\u65e5\u672c-\u6587\u5316")

    def test_ac3_rejects_empty_title(self):
        with self.assertRaisesRegex(ValueError, r"^No Slug for this Title:"):
            slugify("")

    def test_ac3_rejects_title_of_only_spaces(self):
        with self.assertRaisesRegex(ValueError, r"^No Slug for this Title:"):
            slugify("   \t ")

    def test_ac3_rejects_title_of_only_punctuation(self):
        with self.assertRaisesRegex(ValueError, r"^No Slug for this Title:"):
            slugify("?!-- ...")

    def test_ac3_rejects_title_of_only_combining_marks(self):
        with self.assertRaisesRegex(ValueError, r"^No Slug for this Title:"):
            slugify("\u0301\u0308 \u093f")

    def test_ac4_slug_of_exactly_50_characters_is_kept_whole(self):
        self.assertEqual(slugify("a" * 24 + " " + "b" * 25), "a" * 24 + "-" + "b" * 25)

    def test_ac4_group_with_combining_marks_is_kept_whole(self):
        hindi = "\u0939\u093f\u0902\u0926\u0940"
        self.assertEqual(slugify("a" * 44 + " " + hindi), "a" * 44 + "-" + hindi)

    def test_ac4_slug_of_51_characters_drops_its_last_group(self):
        self.assertEqual(slugify("a" * 24 + " " + "b" * 26), "a" * 24)

    def test_ac4_no_hyphen_at_the_end_when_the_cut_falls_on_one(self):
        self.assertEqual(slugify("a" * 49 + " b c"), "a" * 49)

    def test_ac4_group_with_combining_marks_is_dropped_whole(self):
        hindi = "\u0939\u093f\u0902\u0926\u0940"
        self.assertEqual(slugify("a" * 45 + " " + hindi), "a" * 45)

    def test_ac5_first_group_of_60_ascii_letters_gives_the_first_50(self):
        self.assertEqual(slugify("a" * 60 + " more"), "a" * 50)

    def test_ac5_cut_does_not_part_a_letter_from_its_vowel_sign(self):
        ka, sign_i = "\u0915", "\u093f"
        self.assertEqual(slugify(ka * 50 + sign_i + ka * 5), ka * 49)

    def test_ac5_letter_with_more_than_49_marks_gives_the_first_50_characters(self):
        self.assertEqual(slugify("x" + "\u0301" * 60), "x" + "\u0301" * 49)
