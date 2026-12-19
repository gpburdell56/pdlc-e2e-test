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

    def test_ac2_keeps_accented_letters(self):
        self.assertEqual(slugify("Café"), "café")

    def test_ac2_keeps_non_latin_letters(self):
        self.assertEqual(slugify("日本"), "日本")

    def test_ac2_decomposed_accent_gives_same_slug(self):
        self.assertEqual(slugify("Cafe\u0301"), slugify("Caf\u00e9"))
        self.assertEqual(slugify("Cafe\u0301"), "caf\u00e9")

    def test_ac3_slug_of_exactly_50_is_unchanged(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_ac3_slug_of_51_drops_last_run(self):
        title = "a" * 25 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 25)

    def test_ac3_cut_after_hyphen_leaves_no_trailing_hyphen(self):
        title = "a" * 49 + " b"
        self.assertEqual(slugify(title), "a" * 49)

    def test_ac3_long_title_keeps_whole_runs(self):
        slug = slugify("ab3 " * 500)
        self.assertLessEqual(len(slug), 50)
        self.assertEqual(slug, "-".join(["ab3"] * 12))

    def test_ac3_first_run_over_50_is_cut_hard(self):
        self.assertEqual(slugify("a" * 60 + " b"), "a" * 50)

    def test_ac3_decomposed_accents_count_as_one_character(self):
        self.assertEqual(slugify("e\u0301" * 50), "\u00e9" * 50)

    def test_ac4_rejects_empty_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits") as cm:
            slugify("")
        self.assertIn(repr(""), str(cm.exception))

    def test_ac4_rejects_whitespace_only_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits") as cm:
            slugify("   ")
        self.assertIn(repr("   "), str(cm.exception))

    def test_ac4_rejects_punctuation_only_title(self):
        with self.assertRaisesRegex(ValueError, "no letters or digits") as cm:
            slugify("!!!")
        self.assertIn(repr("!!!"), str(cm.exception))

    def test_ac4_message_shows_title_as_given_before_normalizing(self):
        # NFC turns the Greek question mark U+037E into ";".
        with self.assertRaisesRegex(ValueError, "no letters or digits") as cm:
            slugify("\u037e")
        self.assertIn(repr("\u037e"), str(cm.exception))
        self.assertNotIn(repr(";"), str(cm.exception))
