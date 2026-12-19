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

    def test_ac1_long_title_is_never_shortened(self):
        title = " ".join(f"word{i}" for i in range(1000))
        slug = slugify(title)
        self.assertEqual(len(slug.split("-")), 1000)
        self.assertEqual(slug, "-".join(f"word{i}" for i in range(1000)))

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


EMPTY_MESSAGE = "title has no letters or digits that can appear in a slug"


class EmptySlugTest(unittest.TestCase):
    """AC4 — A Title with nothing usable raises ValueError."""

    def assert_raises_empty(self, title):
        with self.assertRaises(ValueError) as caught:
            slugify(title)
        self.assertEqual(str(caught.exception), EMPTY_MESSAGE)

    def test_ac4_empty_string(self):
        self.assert_raises_empty("")

    def test_ac4_whitespace_only(self):
        self.assert_raises_empty("   ")

    def test_ac4_punctuation_only(self):
        self.assert_raises_empty("!!!")

    def test_ac4_no_ascii_form_only(self):
        self.assert_raises_empty("日本")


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
