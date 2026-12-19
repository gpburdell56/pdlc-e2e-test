import unittest

from textkit._runs import split_runs


class SplitRunsTest(unittest.TestCase):
    def test_g1_runs_in_order(self):
        self.assertEqual(split_runs("Hello big World"), ["Hello", "big", "World"])

    def test_g1_punctuation_and_underscore_separate(self):
        self.assertEqual(
            split_runs("Don't--panic_now!"), ["Don", "t", "panic", "now"]
        )

    def test_g1_combining_accent_reads_as_one_letter(self):
        self.assertEqual(split_runs("Cafe\u0301 Bar"), ["Caf\u00e9", "Bar"])

    def test_g1_both_accent_forms_give_same_runs(self):
        self.assertEqual(split_runs("Caf\u00e9"), split_runs("Cafe\u0301"))

    def test_g1_lower_lowercases(self):
        self.assertEqual(split_runs("Hello World", lower=True), ["hello", "world"])

    def test_g1_keeps_case_by_default(self):
        self.assertEqual(split_runs("McKay REPORT"), ["McKay", "REPORT"])

    def test_g1_mark_gained_by_lowercasing_separates(self):
        self.assertEqual(split_runs("\u0130x", lower=True), ["i", "x"])

    def test_g1_keeps_non_ascii_letters(self):
        self.assertEqual(split_runs("Привет 東京 2024"), ["Привет", "東京", "2024"])

    def test_g1_no_letters_or_digits_gives_empty_list(self):
        for text in ["", "   ", "!!! ---", "_"]:
            with self.subTest(text=text):
                self.assertEqual(split_runs(text), [])
