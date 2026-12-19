import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_title_becomes_slug(self):
        self.assertEqual(slugify("  Hello, World!  "), "hello-world")

    def test_ac1_lowercases(self):
        self.assertEqual(slugify("MiXeD Case"), "mixed-case")

    def test_ac1_collapses_runs_of_separators(self):
        self.assertEqual(slugify("a -- b"), "a-b")

    def test_ac1_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("--Hi there!--"), "hi-there")

    def test_ac1_slug_is_unchanged(self):
        self.assertEqual(slugify("hello-world"), "hello-world")

    def test_ac1_keeps_digits(self):
        self.assertEqual(slugify("2024"), "2024")

    def test_ac1_apostrophe_separates_words(self):
        self.assertEqual(slugify("Don't Panic"), "don-t-panic")

    def test_ac1_long_title_is_not_cut(self):
        self.assertEqual(slugify("word " * 500), "-".join(["word"] * 500))

    def test_ac2_accented_letters_lose_accents(self):
        self.assertEqual(slugify("Café"), "cafe")
        self.assertEqual(slugify("Crème Brûlée"), "creme-brulee")

    def test_ac2_compatibility_forms_become_ascii(self):
        self.assertEqual(slugify("ﬁne"), "fine")
        self.assertEqual(slugify("x²"), "x2")

    def test_ac2_non_ascii_without_plain_form_separates_words(self):
        self.assertEqual(slugify("a日b"), "a-b")
        self.assertEqual(slugify("Straße"), "stra-e")
        self.assertEqual(slugify("日本語 x"), "x")

    def test_ac3_empty_title_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "letters or digits"):
            slugify("")

    def test_ac3_title_without_usable_characters_is_rejected(self):
        for title in ["   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, "letters or digits"):
                    slugify(title)

    def test_ac4_none_is_rejected_naming_its_type(self):
        with self.assertRaisesRegex(TypeError, "NoneType"):
            slugify(None)

    def test_ac4_other_non_str_is_rejected_naming_its_type(self):
        for value, type_name in [(b"abc", "bytes"), (42, "int")]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, type_name):
                    slugify(value)
