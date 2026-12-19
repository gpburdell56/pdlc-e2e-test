import unittest
from textkit._name_cleaner import check_max_length, fit_runs, name_runs


class AsciiFoldingTest(unittest.TestCase):
    """G1 — Letters and digits with an ASCII equivalent become ASCII, in the same case."""

    def test_g1_accents_dropped_case_kept(self):
        self.assertEqual(name_runs("Café Über"), ["Cafe", "Uber"])

    def test_g1_sharp_s_becomes_ss(self):
        self.assertEqual(name_runs("Straße"), ["Strasse"])

    def test_g1_capital_sharp_s_becomes_uppercase_ss(self):
        self.assertEqual(name_runs("STRAẞE"), ["STRASSE"])

    def test_g1_ligature_expanded(self):
        self.assertEqual(name_runs("ﬁle"), ["file"])

    def test_g1_full_width_digits(self):
        self.assertEqual(name_runs("２０２６"), ["2026"])

    def test_g1_ascii_letters_keep_case(self):
        self.assertEqual(name_runs("HeLLo"), ["HeLLo"])


class SeparatorTest(unittest.TestCase):
    """G2 — Every other character separates runs."""

    def test_g2_letters_with_no_ascii_form_separate(self):
        self.assertEqual(name_runs("a日本b"), ["a", "b"])

    def test_g2_cyrillic_separates(self):
        self.assertEqual(name_runs("aЖb"), ["a", "b"])

    def test_g2_apostrophe_and_underscore_separate(self):
        self.assertEqual(name_runs("Don't_stop"), ["Don", "t", "stop"])

    def test_g2_spaces_hyphens_slashes_and_punctuation_separate(self):
        self.assertEqual(name_runs("  a - b/c, d!  "), ["a", "b", "c", "d"])

    def test_g2_letter_ascii_only_through_nfkd_separates(self):
        self.assertEqual(name_runs("aℍb"), ["a", "b"])

    def test_g2_nothing_usable_gives_no_runs(self):
        for text in ["", "   ", "!!!", "日本"]:
            with self.subTest(text=text):
                self.assertEqual(name_runs(text), [])


class FitRunsTest(unittest.TestCase):
    """G3 — Only whole runs that fit are kept."""

    def test_g3_all_runs_fit(self):
        self.assertEqual(fit_runs(["ab", "cd", "ef"], "-", 8), "ab-cd-ef")

    def test_g3_keeps_whole_runs_that_fit(self):
        self.assertEqual(fit_runs(["ab", "cd", "ef"], "-", 6), "ab-cd")

    def test_g3_long_first_run_is_cut(self):
        self.assertEqual(fit_runs(["abcdef", "ghi"], "-", 3), "abc")

    def test_g3_none_keeps_all_runs(self):
        runs = ["a" * 40, "b" * 40]
        self.assertEqual(fit_runs(runs, "-", None), "a" * 40 + "-" + "b" * 40)

    def test_g3_exact_fit_keeps_all_runs(self):
        self.assertEqual(fit_runs(["ab", "cd"], "-", 5), "ab-cd")

    def test_g3_other_separator(self):
        self.assertEqual(fit_runs(["Ab", "Cd", "Ef"], "_", 6), "Ab_Cd")
        self.assertEqual(fit_runs(["Ab", "Cd", "Ef"], "_", None), "Ab_Cd_Ef")

    def test_g3_longer_separator_counts_in_length(self):
        self.assertEqual(fit_runs(["ab", "cd", "ef"], "--", 7), "ab--cd")
        self.assertEqual(fit_runs(["ab", "cd"], "--", 5), "ab")


class CheckMaxLengthTest(unittest.TestCase):
    """G4 — A max_length that is not a whole number of at least 1 is rejected."""

    def test_g4_str_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not str$"):
            check_max_length("50")

    def test_g4_float_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not float$"):
            check_max_length(5.0)

    def test_g4_bool_raises_type_error(self):
        for value in [True, False]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not bool$"):
                    check_max_length(value)

    def test_g4_zero_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not 0$"):
            check_max_length(0)

    def test_g4_negative_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not -5$"):
            check_max_length(-5)

    def test_g4_none_and_ints_of_at_least_1_are_accepted(self):
        for value in [None, 1, 50]:
            with self.subTest(value=value):
                self.assertIsNone(check_max_length(value))
