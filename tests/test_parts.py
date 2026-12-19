import unittest
from textkit._parts import check_limit, join_parts, title_parts


class TitlePartsTest(unittest.TestCase):
    def test_g1_keeps_letter_case_and_drops_symbols(self):
        self.assertEqual(title_parts("Crème Brûlée!"), ["Creme", "Brulee"])

    def test_g1_compatibility_forms_become_ascii(self):
        self.assertEqual(title_parts("ﬁne"), ["fine"])
        self.assertEqual(title_parts("x²"), ["x2"])

    def test_g1_non_ascii_without_plain_form_separates_parts(self):
        self.assertEqual(title_parts("a日b"), ["a", "b"])

    def test_g1_apostrophe_separates_parts(self):
        self.assertEqual(title_parts("Don't"), ["Don", "t"])

    def test_g1_no_empty_strings(self):
        self.assertEqual(title_parts("--Hi,  there!--"), ["Hi", "there"])

    def test_g1_title_with_no_title_parts_gives_empty_list(self):
        for title in ["", "   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                self.assertEqual(title_parts(title), [])


class JoinPartsTest(unittest.TestCase):
    def test_g2_leading_parts_within_the_limit(self):
        self.assertEqual(join_parts(["the", "quick", "brown", "fox"], "-", 12), "the-quick")

    def test_g2_everything_joined_when_it_fits(self):
        self.assertEqual(join_parts(["a", "b", "c"], "-", 5), "a-b-c")

    def test_g2_no_limit_with_none(self):
        self.assertEqual(join_parts(["word"] * 100, "-", None), "-".join(["word"] * 100))

    def test_g2_first_part_longer_than_limit_is_cut_at_limit(self):
        self.assertEqual(join_parts(["x" * 60, "y"], "-", 50), "x" * 50)

    def test_g2_stops_at_first_part_that_does_not_fit(self):
        self.assertEqual(join_parts(["Intro", "x" * 60, "end"], "_", 20), "Intro")

    def test_g2_separator_length_counts(self):
        self.assertEqual(join_parts(["ab", "cd"], "__", 5), "ab")
        self.assertEqual(join_parts(["ab", "cd"], "__", 6), "ab__cd")

    def test_g2_any_separator(self):
        self.assertEqual(join_parts(["Creme", "Brulee"], "_", None), "Creme_Brulee")


class CheckLimitTest(unittest.TestCase):
    def test_g3_limit_that_is_not_an_int_is_rejected_with_exact_message(self):
        for value, type_name in [("50", "str"), (50.0, "float"), (True, "bool"), (False, "bool")]:
            with self.subTest(max_length=value):
                with self.assertRaises(TypeError) as cm:
                    check_limit(value)
                self.assertEqual(
                    str(cm.exception), f"max_length must be an int or None, not {type_name}"
                )

    def test_g3_limit_below_one_is_rejected_with_exact_message(self):
        for value in [0, -1]:
            with self.subTest(max_length=value):
                with self.assertRaises(ValueError) as cm:
                    check_limit(value)
                self.assertEqual(str(cm.exception), "max_length must be at least 1")

    def test_g3_valid_limits_pass(self):
        for value in [None, 1, 50]:
            with self.subTest(max_length=value):
                self.assertIsNone(check_limit(value))
