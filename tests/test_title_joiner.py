import unittest
from textkit.title_joiner import join_title


class JoinTitleTest(unittest.TestCase):
    def test_g1_keeps_letters_and_digits_in_their_letter_case(self):
        self.assertEqual(join_title("7Up2Date", "-", 50), "7Up2Date")

    def test_g2_run_of_other_characters_becomes_one_separator(self):
        for title in ("this that", "this/that", "this_that", "this -_& that"):
            with self.subTest(title=title):
                self.assertEqual(join_title(title, "-", 50), "this-that")

    def test_g2_uses_the_given_separator(self):
        self.assertEqual(join_title("Don't-panic", "_", 50), "Don_t_panic")

    def test_g2_no_separator_at_start_or_end(self):
        self.assertEqual(join_title("  -- (Hello)!\n", "-", 50), "Hello")

    def test_g3_keeps_letters_of_every_language(self):
        self.assertEqual(join_title("Été 日本語", "-", 50), "Été-日本語")

    def test_g3_same_result_however_accent_is_stored(self):
        self.assertEqual(join_title("Caf\u00e9", "-", 50), "Caf\u00e9")
        self.assertEqual(join_title("Cafe\u0301", "-", 50), "Caf\u00e9")

    def test_g3_keeps_vowel_signs(self):
        self.assertEqual(join_title("हिन्दी भाषा", "-", 50), "हिन्दी-भाषा")

    def test_g3_drops_mark_that_follows_no_letter(self):
        self.assertEqual(join_title("a \u0301b", "-", 50), "a-b")

    def test_g3_keeps_other_unicode_numbers(self):
        self.assertEqual(join_title("10 m² ½", "-", 50), "10-m²-½")

    def test_g4_title_with_no_letters_or_digits_gives_empty_result(self):
        for title in ("", "   ", "?!_-", "\u0301"):
            with self.subTest(title=title):
                self.assertEqual(join_title(title, "-", 50), "")
