import unittest
from textkit import slugify


class SlugifyTest(unittest.TestCase):
    def test_ac1_puts_letters_in_lower_case(self):
        self.assertEqual(slugify("Hello"), "hello")

    def test_ac1_keeps_letters_and_digits_in_order(self):
        self.assertEqual(slugify("7Up2Date"), "7up2date")

    def test_ac1_keeps_title_of_only_digits(self):
        self.assertEqual(slugify("2026"), "2026")

    def test_ac2_space_becomes_hyphen(self):
        self.assertEqual(slugify("hello big world"), "hello-big-world")

    def test_ac2_punctuation_becomes_hyphen(self):
        self.assertEqual(slugify("either/or"), "either-or")

    def test_ac2_apostrophe_becomes_hyphen(self):
        self.assertEqual(slugify("Don't panic"), "don-t-panic")

    def test_ac2_underscore_becomes_hyphen(self):
        self.assertEqual(slugify("snake_case"), "snake-case")

    def test_ac2_run_of_mixed_characters_becomes_one_hyphen(self):
        self.assertEqual(slugify("this -_& that"), "this-that")

    def test_ac2_no_hyphen_at_start_or_end(self):
        self.assertEqual(slugify("  -- (hello)!\n"), "hello")

    def test_ac3_same_slug_however_accent_is_stored(self):
        self.assertEqual(slugify("Caf\u00e9 noir"), "caf\u00e9-noir")
        self.assertEqual(slugify("Cafe\u0301 noir"), "caf\u00e9-noir")

    def test_ac3_accented_capital_is_put_in_lower_case(self):
        self.assertEqual(slugify("\u00c9t\u00e9"), "\u00e9t\u00e9")
        self.assertEqual(slugify("E\u0301te\u0301"), "\u00e9t\u00e9")

    def test_ac3_keeps_letters_without_case(self):
        self.assertEqual(slugify("日本語"), "日本語")

    def test_ac3_keeps_vowel_signs(self):
        self.assertEqual(slugify("हिन्दी भाषा"), "हिन्दी-भाषा")

    def test_ac3_drops_mark_that_follows_no_letter(self):
        self.assertEqual(slugify("a \u0301b"), "a-b")

    def test_ac3_keeps_other_unicode_numbers(self):
        self.assertEqual(slugify("10 m² ½"), "10-m²-½")

    def test_ac4_refuses_title_with_no_letters_or_digits(self):
        refused = (
            ("", 0),
            ("?", 1),
            ("\u0301", 1),
            ("   ", 3),
            ("?!_-", 4),
            (" ?! * ", 6),
            ("?" * 80, 80),
            # Stored as two characters, which Unicode can also store as one.
            ("=\u0338", 2),
        )
        for title, number in refused:
            message = (
                r"^No Slug for this Title:.*no letters or digits"
                rf".*\(number of characters: {number}\)\Z"
            )
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, message):
                    slugify(title)

    def test_ac5_cuts_at_last_hyphen_when_limit_falls_inside_letters(self):
        title = "a" * 20 + " " + "b" * 20 + " " + "c" * 20
        self.assertEqual(slugify(title), "a" * 20 + "-" + "b" * 20)

    def test_ac5_cuts_at_hyphen_in_place_50(self):
        title = "a" * 20 + " " + "b" * 28 + " " + "c" * 5
        self.assertEqual(slugify(title), "a" * 20 + "-" + "b" * 28)

    def test_ac5_keeps_first_50_when_hyphen_is_in_place_51(self):
        title = "a" * 20 + " " + "b" * 29 + " " + "c" * 5
        self.assertEqual(slugify(title), "a" * 20 + "-" + "b" * 29)

    def test_ac5_keeps_slug_of_exactly_50(self):
        title = "a" * 20 + " " + "b" * 29
        self.assertEqual(slugify(title), "a" * 20 + "-" + "b" * 29)

    def test_ac5_cuts_at_hyphen_from_apostrophe(self):
        title = "a" * 46 + " don't panic"
        self.assertEqual(slugify(title), "a" * 46 + "-don")

    def test_ac5_cuts_unbroken_run_at_50(self):
        self.assertEqual(slugify("a" * 51), "a" * 50)

    def test_ac5_cuts_at_50_when_first_hyphen_is_past_limit(self):
        self.assertEqual(slugify("a" * 55 + " bbb"), "a" * 50)

    def test_ac5_cuts_long_japanese_title_at_50(self):
        self.assertEqual(slugify("日本語" * 20), "日本語" * 16 + "日本")

    def test_ac5_counts_characters_of_slug_not_title(self):
        # Each stored as two characters in the Title and one in the Slug.
        self.assertEqual(slugify("e\u0301" * 50), "\u00e9" * 50)
        self.assertEqual(slugify("e\u0301" * 51), "\u00e9" * 50)

    def test_ac6_new_becomes_new_page(self):
        for title in ("new", "New", " NEW! "):
            with self.subTest(title=title):
                self.assertEqual(slugify(title), "new-page")

    def test_ac6_title_shortened_to_new_becomes_new_page(self):
        self.assertEqual(slugify("New " + "a" * 50), "new-page")

    def test_ac6_keeps_slugs_that_only_contain_new(self):
        self.assertEqual(slugify("News"), "news")
        self.assertEqual(slugify("New ideas"), "new-ideas")
        self.assertEqual(slugify("What is new"), "what-is-new")
