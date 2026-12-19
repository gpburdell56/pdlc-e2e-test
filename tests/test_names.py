import unittest
from textkit._names import ascii_parts, check_max_length, join_within


class AsciiPartsTest(unittest.TestCase):
    def test_g1_removes_accents(self):
        self.assertEqual(ascii_parts("Crème Brûlée"), ["Creme", "Brulee"])

    def test_g1_expands_compatibility_forms(self):
        self.assertEqual(ascii_parts("ﬁle x²"), ["file", "x2"])

    def test_g1_keeps_case(self):
        self.assertEqual(ascii_parts("MiXeD Case"), ["MiXeD", "Case"])

    def test_g1_apostrophe_separates_parts(self):
        self.assertEqual(ascii_parts("Don't"), ["Don", "t"])

    def test_g1_character_with_no_ascii_form_separates_parts(self):
        self.assertEqual(ascii_parts("a日b"), ["a", "b"])

    def test_g1_no_ascii_part_gives_empty_list(self):
        for text in ["", "!!!", "日本語"]:
            with self.subTest(text=text):
                self.assertEqual(ascii_parts(text), [])


class JoinWithinTest(unittest.TestCase):
    def test_g2_parts_that_fit_are_joined_whole(self):
        self.assertEqual(join_within(["ab", "cd"], "-", 5), "ab-cd")

    def test_g2_too_long_is_cut_to_leading_parts(self):
        self.assertEqual(join_within(["ab", "cd", "ef"], "-", 6), "ab-cd")
        self.assertEqual(join_within(["ab", "cd", "ef"], "_", 7), "ab_cd")

    def test_g2_first_part_longer_than_limit_is_cut_at_limit(self):
        self.assertEqual(join_within(["abcdef", "gh"], "-", 4), "abcd")

    def test_g2_none_joins_all(self):
        parts = ["word"] * 500
        self.assertEqual(join_within(parts, "_", None), "_".join(parts))

    def test_g2_join_exactly_at_limit_is_whole(self):
        self.assertEqual(join_within(["ab", "cd"], "_", 5), "ab_cd")
        self.assertEqual(join_within(["abcd"], "-", 4), "abcd")


class CheckMaxLengthTest(unittest.TestCase):
    def test_g3_wrong_type_raises_type_error_naming_type(self):
        for value, name in [("10", "str"), (1.5, "float"), (True, "bool")]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError) as caught:
                    check_max_length(value)
                self.assertIn(name, str(caught.exception))

    def test_g3_below_one_raises_value_error(self):
        for value in [0, -1]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "max_length must be at least 1"):
                    check_max_length(value)

    def test_g3_none_and_one_pass(self):
        self.assertIsNone(check_max_length(None))
        self.assertIsNone(check_max_length(1))
