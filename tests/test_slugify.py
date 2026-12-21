import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_plain_title(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_ac1_runs_of_punctuation_and_spaces_collapse(self):
        self.assertEqual(slugify("Hello,  -- World!?  Again"), "hello-world-again")

    def test_ac1_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("  ...Hello World!!  "), "hello-world")

    def test_ac1_digits_are_kept(self):
        self.assertEqual(slugify("Top 10 Tips for 2026"), "top-10-tips-for-2026")

    def test_ac1_uppercase_is_lowered(self):
        self.assertEqual(slugify("HELLO"), "hello")

    def test_ac1_letters_from_other_scripts_are_kept(self):
        self.assertEqual(slugify("Café Ünïcode"), "café-ünïcode")
        self.assertEqual(slugify("Привет мир"), "привет-мир")

    def test_ac1_decomposed_accent_gives_same_slug(self):
        self.assertEqual(slugify("Cafe\u0301"), slugify("Café"))
        self.assertEqual(slugify("Cafe\u0301"), "café")

    def test_ac1_dotted_capital_i_gives_no_hyphen(self):
        slug = slugify("İstanbul")
        self.assertNotIn("-", slug)
        self.assertEqual(slug, "i\u0307stanbul")

    def assert_rejected(self, title):
        with self.assertRaises(ValueError) as cm:
            slugify(title)
        self.assertTrue(
            str(cm.exception).startswith("No Slug for this Title:"),
            str(cm.exception),
        )

    def test_ac2_rejects_empty_title(self):
        self.assert_rejected("")

    def test_ac2_rejects_title_of_only_spaces(self):
        self.assert_rejected("   \t ")

    def test_ac2_rejects_title_of_only_punctuation(self):
        self.assert_rejected("!?-- ...")

    def test_ac2_rejects_title_of_only_combining_marks(self):
        self.assert_rejected("\u0301\u0308")

    def test_ac3_slug_of_exactly_50_characters_is_kept_whole(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_ac3_slug_of_51_characters_drops_last_group(self):
        title = "a" * 24 + " " + "b" * 26
        self.assertEqual(slugify(title), "a" * 24)

    def test_ac3_shorter_group_after_dropped_group_is_not_kept(self):
        title = "a" * 24 + " " + "b" * 26 + " c"
        self.assertEqual(slugify(title), "a" * 24)

    def test_ac3_keeps_most_leading_whole_groups_without_trailing_hyphen(self):
        slug = slugify("word " * 20)
        self.assertEqual(slug, "-".join(["word"] * 10))
        self.assertLessEqual(len(slug), 50)
        self.assertFalse(slug.endswith("-"))

    def test_ac3_first_group_of_exactly_50_characters_is_kept_whole(self):
        self.assertEqual(slugify("a" * 50), "a" * 50)
        self.assertEqual(slugify("a" * 50 + " more"), "a" * 50)

    def test_ac3_over_long_first_group_is_cut_to_50_characters(self):
        self.assertEqual(slugify("a" * 60), "a" * 50)
        self.assertEqual(slugify("a" * 60 + " more words"), "a" * 50)

    def test_ac3_cut_does_not_separate_letter_from_its_mark(self):
        # "q" with an acute accent has no composed form, so NFC keeps the
        # mark as its own character: the 51st character is the mark.
        self.assertEqual(slugify("a" * 49 + "q\u0301" + "zzz"), "a" * 49)

    def test_ac3_cut_does_not_separate_letter_from_several_marks(self):
        self.assertEqual(slugify("a" * 48 + "q\u0301\u0302" + "zzz"), "a" * 48)

    def test_ac3_cut_keeps_letter_whose_marks_fit(self):
        self.assertEqual(slugify("a" * 48 + "q\u0301" + "zzz"), "a" * 48 + "q\u0301")


if __name__ == "__main__":
    unittest.main()
