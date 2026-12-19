import unittest
from textkit._ascii_parts import ascii_parts, check_max_length, fit_parts


class AsciiPartsTest(unittest.TestCase):
    def test_g1_runs_keep_case(self):
        self.assertEqual(ascii_parts("Hello, World!"), ["Hello", "World"])

    def test_g1_accents_are_removed(self):
        self.assertEqual(ascii_parts("Crème Brûlée"), ["Creme", "Brulee"])

    def test_g1_compatibility_forms_become_ascii(self):
        self.assertEqual(ascii_parts("ﬁne"), ["fine"])
        self.assertEqual(ascii_parts("x²"), ["x2"])

    def test_g1_apostrophe_separates_runs(self):
        self.assertEqual(ascii_parts("Don't"), ["Don", "t"])

    def test_g1_character_without_plain_form_separates_runs(self):
        self.assertEqual(ascii_parts("a日b"), ["a", "b"])

    def test_g1_no_runs_gives_empty_list(self):
        for text in ["", "!!!", "日本語"]:
            with self.subTest(text=text):
                self.assertEqual(ascii_parts(text), [])


class FitPartsTest(unittest.TestCase):
    def test_g2_joined_whole_when_it_fits(self):
        self.assertEqual(fit_parts(["ab", "cd"], "_", 5), "ab_cd")

    def test_g2_only_leading_parts_that_fit_are_kept(self):
        self.assertEqual(fit_parts(["ab", "cd", "ef"], "-", 6), "ab-cd")

    def test_g2_none_means_no_limit(self):
        parts = ["word"] * 500
        self.assertEqual(fit_parts(parts, "_", None), "_".join(parts))

    def test_g2_parts_after_one_that_does_not_fit_are_dropped(self):
        self.assertEqual(fit_parts(["ab", "x" * 10, "c"], "_", 6), "ab")

    def test_g2_first_part_longer_than_limit_is_cut_at_limit(self):
        self.assertEqual(fit_parts(["abcdefgh", "ij"], "_", 3), "abc")

    def test_g2_separator_counts_toward_the_length(self):
        # "ab" + "--" + "cd" is 6 characters: it doesn't fit within 5.
        self.assertEqual(fit_parts(["ab", "cd"], "--", 5), "ab")
        self.assertEqual(fit_parts(["ab", "cd"], "--", 6), "ab--cd")


class CheckMaxLengthTest(unittest.TestCase):
    def test_g3_non_int_is_rejected_naming_its_type(self):
        for value, type_name in [("50", "str"), (5.0, "float"), (True, "bool")]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(
                    TypeError, f"^max_length must be an int or None, not {type_name}$"
                ):
                    check_max_length(value, 1)

    def test_g3_value_below_minimum_is_rejected_naming_the_minimum(self):
        for value, minimum in [(4, 5), (0, 1), (-1, 1)]:
            with self.subTest(max_length=value, minimum=minimum):
                with self.assertRaisesRegex(
                    ValueError, f"^max_length must be at least {minimum}$"
                ):
                    check_max_length(value, minimum)

    def test_g3_good_values_pass(self):
        for value, minimum in [(None, 5), (5, 5), (50, 1), (1, 1)]:
            with self.subTest(max_length=value, minimum=minimum):
                self.assertIsNone(check_max_length(value, minimum))
