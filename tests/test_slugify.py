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

    def test_ac6_none_means_no_limit(self):
        self.assertEqual(
            slugify("word " * 500, max_length=None), "-".join(["word"] * 500)
        )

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
        with self.assertRaisesRegex(ValueError, "letters or digits") as cm:
            slugify("")
        self.assertIn(repr(""), str(cm.exception))

    def test_ac3_title_without_usable_characters_is_rejected(self):
        for title in ["   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, "letters or digits") as cm:
                    slugify(title)
                self.assertIn(repr(title), str(cm.exception))

    def test_ac3_message_shows_the_title_as_given(self):
        # NFKD turns "…" into "...": the message must show the Title as passed.
        with self.assertRaisesRegex(ValueError, "letters or digits") as cm:
            slugify("…")
        self.assertIn(repr("…"), str(cm.exception))
        self.assertNotIn(repr("..."), str(cm.exception))

    def test_ac4_none_is_rejected_naming_its_type(self):
        with self.assertRaisesRegex(TypeError, "NoneType"):
            slugify(None)

    def test_ac4_other_non_str_is_rejected_naming_its_type(self):
        for value, type_name in [(b"abc", "bytes"), (42, "int")]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, type_name):
                    slugify(value)

    def test_ac5_long_slug_is_cut_to_leading_slug_parts(self):
        self.assertEqual(slugify("word " * 20), "-".join(["word"] * 10))

    def test_ac5_slug_of_exactly_the_limit_comes_back_whole(self):
        slug = "a" * 48 + "-b"
        self.assertEqual(len(slug), 50)
        self.assertEqual(slugify("a" * 48 + " b"), slug)

    def test_ac5_cut_where_a_slug_part_ends_at_the_limit(self):
        self.assertEqual(slugify("a" * 50 + " b"), "a" * 50)

    def test_ac5_slug_part_that_does_not_fit_is_dropped_whole(self):
        self.assertEqual(slugify("Intro " + "x" * 60), "intro")

    def test_ac5_slug_parts_after_one_that_does_not_fit_are_dropped(self):
        self.assertEqual(slugify("Intro " + "x" * 60 + " end"), "intro")

    def test_ac5_first_slug_part_longer_than_limit_is_cut_at_limit(self):
        self.assertEqual(slugify("x" * 60), "x" * 50)

    def test_ac5_limit_counts_the_slugs_characters(self):
        self.assertEqual(slugify("é" * 60), "e" * 50)

    def test_ac5_caller_sets_the_limit(self):
        self.assertEqual(
            slugify("The Quick Brown Fox Jumps", max_length=20), "the-quick-brown-fox"
        )

    def test_ac5_limit_of_one_keeps_one_character(self):
        self.assertEqual(slugify("Hello World", max_length=1), "h")

    def test_ac7_limit_below_one_is_rejected(self):
        for value in [0, -1]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(ValueError, "max_length must be at least 1"):
                    slugify("hello", max_length=value)

    def test_ac7_limit_that_is_not_an_int_is_rejected_naming_its_type(self):
        for value, type_name in [("50", "str"), (50.0, "float"), (True, "bool")]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(TypeError, f"max_length .* not {type_name}$"):
                    slugify("hello", max_length=value)
