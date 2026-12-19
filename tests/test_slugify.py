import unittest
from textkit import slugify

SLUG_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"


class SlugRunsTest(unittest.TestCase):
    """AC1 — Runs of letters and digits joined by single hyphens."""

    def test_ac1_punctuation_and_spaces_separate_runs(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")

    def test_ac1_no_leading_or_trailing_hyphen(self):
        self.assertEqual(slugify("  --Hi--  "), "hi")

    def test_ac1_mixed_separators_give_one_hyphen(self):
        self.assertEqual(slugify("a  -_/ b"), "a-b")

    def test_ac1_apostrophe_separates_runs(self):
        self.assertEqual(slugify("Don't stop"), "don-t-stop")

    def test_ac1_existing_slug_is_unchanged(self):
        self.assertEqual(slugify("hello-world"), "hello-world")

    def test_ac1_digits_only(self):
        self.assertEqual(slugify("2026"), "2026")

    def test_ac1_lowercases(self):
        self.assertEqual(slugify("HeLLo"), "hello")

    def test_ac1_results_match_slug_pattern(self):
        titles = ["Hello, World!", "  --Hi--  ", "a  -_/ b", "Don't stop", "x__y", "-a-"]
        for title in titles:
            with self.subTest(title=title):
                self.assertRegex(slugify(title), SLUG_PATTERN)


class AccentFoldingTest(unittest.TestCase):
    """AC2 — Letters and digits with an ASCII equivalent become ASCII."""

    def test_ac2_accent_dropped(self):
        self.assertEqual(slugify("Café"), "cafe")

    def test_ac2_sharp_s_becomes_ss(self):
        self.assertEqual(slugify("Straße"), "strasse")

    def test_ac2_accented_capitals_across_words(self):
        self.assertEqual(slugify("Café Über"), "cafe-uber")

    def test_ac2_tilde_dropped(self):
        self.assertEqual(slugify("Señor"), "senor")

    def test_ac2_single_accented_capital(self):
        self.assertEqual(slugify("É"), "e")

    def test_ac2_ligature_expanded(self):
        self.assertEqual(slugify("ﬁle"), "file")

    def test_ac2_full_width_digits(self):
        self.assertEqual(slugify("２０２６"), "2026")


class NonAsciiSeparatorTest(unittest.TestCase):
    """AC3 — Letters with no ASCII form separate runs."""

    def test_ac3_cjk_between_letters_separates(self):
        self.assertEqual(slugify("a日本b"), "a-b")

    def test_ac3_cjk_word_between_words(self):
        self.assertEqual(slugify("Tokyo 日本 2026"), "tokyo-2026")

    def test_ac3_leading_cyrillic_leaves_no_hyphen(self):
        self.assertEqual(slugify("Жa"), "a")


class LengthCapTest(unittest.TestCase):
    """AC6 — A Slug longer than the maximum length keeps the whole Slug parts that fit."""

    def test_ac6_51_characters_drops_last_part(self):
        title = "a" * 25 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 25)

    def test_ac6_exactly_50_characters_is_unchanged(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(slugify(title), "a" * 24 + "-" + "b" * 25)

    def test_ac6_result_is_longest_whole_part_prefix(self):
        titles = [
            "The Quick Brown Fox Jumps Over The Lazy Dog And Keeps On Running Away",
            "Café: Hello, World! " * 5,
            "a " * 40,
            "x" * 30 + " " + "y" * 19 + " z",
        ]
        for title in titles:
            with self.subTest(title=title):
                full = slugify(title, max_length=None)
                slug = slugify(title)
                self.assertLessEqual(len(slug), 50)
                self.assertRegex(slug, SLUG_PATTERN)
                self.assertTrue((full + "-").startswith(slug + "-"))
                next_part = full[len(slug) + 1:].split("-")[0]
                self.assertGreater(len(slug) + 1 + len(next_part), 50)

    def test_ac6_very_long_title_gives_at_most_50_characters(self):
        title = " ".join(f"word{i}" for i in range(1000))
        self.assertGreater(len(title), 5000)
        slug = slugify(title)
        self.assertLessEqual(len(slug), 50)
        self.assertRegex(slug, SLUG_PATTERN)

    def test_ac6_explicit_limit_ending_on_a_part(self):
        self.assertEqual(slugify("ab cd ef", max_length=5), "ab-cd")

    def test_ac6_explicit_limit_at_hyphen_leaves_no_trailing_hyphen(self):
        self.assertEqual(slugify("ab cd ef", max_length=6), "ab-cd")

    def test_ac6_larger_limit_keeps_more_parts(self):
        title = " ".join(f"word{i}" for i in range(20))
        expected = "-".join(f"word{i}" for i in range(13))
        self.assertEqual(len(expected), 80)
        self.assertEqual(slugify(title, max_length=80), expected)
        self.assertLess(len(slugify(title)), len(expected))


class LongFirstPartTest(unittest.TestCase):
    """AC7 — A first Slug part longer than the maximum length is cut at the limit."""

    def test_ac7_long_first_part_cut_to_default_limit(self):
        self.assertEqual(slugify("a" * 60 + " tail"), "a" * 50)

    def test_ac7_long_digit_run_cut_to_default_limit(self):
        digits = "1234567890" * 7
        self.assertEqual(slugify(digits), digits[:50])

    def test_ac7_explicit_small_limit(self):
        self.assertEqual(slugify("abcdef ghi", max_length=3), "abc")

    def test_ac7_limit_of_one_gives_one_character(self):
        self.assertEqual(slugify("Hello World", max_length=1), "h")


class NoLimitTest(unittest.TestCase):
    """AC8 — max_length=None turns the limit off."""

    def test_ac8_long_title_is_not_shortened(self):
        title = " ".join(f"word{i}" for i in range(1000))
        slug = slugify(title, max_length=None)
        self.assertEqual(len(slug.split("-")), 1000)
        self.assertEqual(slug, "-".join(f"word{i}" for i in range(1000)))


EMPTY_MESSAGE = "title has no letters or digits that can appear in a slug"


class EmptySlugTest(unittest.TestCase):
    """AC4 — A Title with nothing usable raises ValueError."""

    def assert_raises_empty(self, title):
        with self.assertRaises(ValueError) as caught:
            slugify(title)
        self.assertEqual(str(caught.exception), EMPTY_MESSAGE + ": " + repr(title))

    def test_ac4_empty_string(self):
        self.assert_raises_empty("")

    def test_ac4_whitespace_only(self):
        self.assert_raises_empty("   ")

    def test_ac4_punctuation_only(self):
        self.assert_raises_empty("!!!")

    def test_ac4_no_ascii_form_only(self):
        self.assert_raises_empty("日本")

    def test_ac4_message_shows_title_as_given_not_casefolded(self):
        self.assert_raises_empty("Ж!")

    def test_ac4_message_examples_from_spec(self):
        with self.assertRaises(ValueError) as caught:
            slugify("!!!")
        self.assertEqual(
            str(caught.exception),
            "title has no letters or digits that can appear in a slug: '!!!'",
        )
        with self.assertRaises(ValueError) as caught:
            slugify("")
        self.assertEqual(
            str(caught.exception),
            "title has no letters or digits that can appear in a slug: ''",
        )

    def test_ac4_long_title_appears_in_full(self):
        self.assert_raises_empty("!" * 500)


class NonStringTest(unittest.TestCase):
    """AC5 — Input that is not a string raises TypeError."""

    def test_ac5_none_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^title must be a str, not NoneType$"):
            slugify(None)

    def test_ac5_int_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^title must be a str, not int$"):
            slugify(123)

    def test_ac5_bytes_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^title must be a str, not bytes$"):
            slugify(b"bytes")


class BadMaxLengthTest(unittest.TestCase):
    """AC9 — A max_length that is not a whole number of at least 1 is rejected."""

    def test_ac9_str_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not str$"):
            slugify("hello", max_length="50")

    def test_ac9_float_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not float$"):
            slugify("hello", max_length=5.0)

    def test_ac9_true_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not bool$"):
            slugify("hello", max_length=True)

    def test_ac9_false_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not bool$"):
            slugify("hello", max_length=False)

    def test_ac9_zero_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not 0$"):
            slugify("hello", max_length=0)

    def test_ac9_negative_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not -5$"):
            slugify("hello", max_length=-5)

    def test_ac9_max_length_checked_before_title_content(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not 0$"):
            slugify("!!!", max_length=0)
