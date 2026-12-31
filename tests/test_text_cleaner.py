import unittest
from textkit import _FirstWordTooLong, _NoLettersOrDigits, _clean_text


class TextCleanerTest(unittest.TestCase):
    def test_text_cleaner_g1_keeps_letter_case(self):
        self.assertEqual(_clean_text("Hello McCAF\u00c9", "-"), "Hello-McCAF\u00c9")

    def test_text_cleaner_g2_uses_the_separator_it_is_given(self):
        for separator in ("-", "_"):
            with self.subTest(separator=separator):
                self.assertEqual(
                    _clean_text(" -_A & b-c_d!", separator),
                    separator.join(["A", "b", "c", "d"]),
                )

    def test_text_cleaner_g3_gives_one_result_for_both_stored_forms(self):
        self.assertEqual(_clean_text("\u00c9t\u00e9", "_"), "\u00c9t\u00e9")
        self.assertEqual(_clean_text("E\u0301te\u0301", "_"), "\u00c9t\u00e9")

    def test_text_cleaner_g4_leaves_out_apostrophes(self):
        self.assertEqual(_clean_text("Don't Don\u2019t", "_"), "Dont_Dont")

    def test_text_cleaner_g5_ends_before_first_word_that_does_not_fit(self):
        self.assertEqual(
            _clean_text("A" * 24 + " " + "B" * 25, "_"), "A" * 24 + "_" + "B" * 25
        )
        self.assertEqual(_clean_text("A" * 24 + " " + "B" * 26 + " c", "_"), "A" * 24)

    def test_text_cleaner_g6_refuses_text_with_no_letters_or_digits(self):
        for text in ("", "   ", "!?", "'", "_", "\u0301"):
            with self.subTest(text=text):
                with self.assertRaises(_NoLettersOrDigits):
                    _clean_text(text, "_")

    def test_text_cleaner_g7_refuses_text_whose_first_word_is_too_long(self):
        for text in ("A" * 51, "& " + "A" * 51 + " b", "-".join(["Abcd"] * 11)):
            with self.subTest(text=text):
                with self.assertRaises(_FirstWordTooLong):
                    _clean_text(text, "_")
