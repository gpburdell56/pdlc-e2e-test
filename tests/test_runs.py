import unittest

from textkit._runs import fit_runs, split_runs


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


class FitRunsTest(unittest.TestCase):
    def test_g2_all_runs_fit(self):
        self.assertEqual(fit_runs(["ab", "cd"], "-", 10), "ab-cd")

    def test_g2_drops_whole_runs_that_do_not_fit(self):
        self.assertEqual(fit_runs(["ab", "cd", "ef"], "-", 6), "ab-cd")

    def test_g2_over_long_first_run_cut_hard(self):
        self.assertEqual(fit_runs(["abcdefgh", "ij"], "-", 5), "abcde")

    def test_g2_exact_limit_fits(self):
        self.assertEqual(fit_runs(["ab", "cd"], "-", 5), "ab-cd")

    def test_g2_one_under_the_limit_drops_the_run(self):
        self.assertEqual(fit_runs(["ab", "cd"], "-", 4), "ab")

    def test_g2_any_joiner(self):
        self.assertEqual(fit_runs(["ab", "cd", "ef"], "__", 6), "ab__cd")

    def test_g2_stops_at_first_run_that_does_not_fit(self):
        self.assertEqual(fit_runs(["ab", "cdefgh", "i"], "-", 6), "ab")
