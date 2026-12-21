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

    def test_ac2_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            slugify("")

    def test_ac2_rejects_title_of_only_spaces(self):
        with self.assertRaises(ValueError):
            slugify("   \t ")

    def test_ac2_rejects_title_of_only_punctuation(self):
        with self.assertRaises(ValueError):
            slugify("!?-- ...")

    def test_ac2_rejects_title_of_only_combining_marks(self):
        with self.assertRaises(ValueError):
            slugify("\u0301\u0308")

    def test_ac3_slug_of_exactly_50_characters_is_kept_whole(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_ac3_slug_of_51_characters_drops_last_group(self):
        title = "a" * 24 + " " + "b" * 26
        self.assertEqual(slugify(title), "a" * 24)

    def test_ac3_keeps_most_leading_whole_groups_without_trailing_hyphen(self):
        slug = slugify("word " * 20)
        self.assertEqual(slug, "-".join(["word"] * 10))
        self.assertLessEqual(len(slug), 50)
        self.assertFalse(slug.endswith("-"))


if __name__ == "__main__":
    unittest.main()
