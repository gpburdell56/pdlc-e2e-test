import unittest
from textkit._title_folding import title_words


class TitleFoldingTest(unittest.TestCase):
    def test_g1_accents_folded_and_case_kept(self):
        self.assertEqual(title_words("Café Menü!"), ["Cafe", "Menu"])

    def test_g1_digits_are_kept(self):
        self.assertEqual(title_words("Q3 2026"), ["Q3", "2026"])

    def test_g1_cjk_is_a_separator(self):
        self.assertEqual(title_words("a日b"), ["a", "b"])

    def test_g1_sharp_s_is_a_separator(self):
        self.assertEqual(title_words("Straße"), ["Stra", "e"])

    def test_g1_ligature_is_a_separator(self):
        self.assertEqual(title_words("aﬁb"), ["a", "b"])

    def test_g1_superscript_is_a_separator(self):
        self.assertEqual(title_words("x²y"), ["x", "y"])

    def test_g1_apostrophe_is_a_separator(self):
        self.assertEqual(title_words("Don't stop"), ["Don", "t", "stop"])

    def assert_nothing_to_keep(self, title):
        with self.assertRaises(ValueError) as caught:
            title_words(title)
        self.assertEqual(str(caught.exception), f"title has no ASCII letters or digits: {title!r}")

    def test_g2_empty_title_is_an_error(self):
        self.assert_nothing_to_keep("")

    def test_g2_blank_title_is_an_error(self):
        self.assert_nothing_to_keep("   ")

    def test_g2_punctuation_only_title_is_an_error(self):
        self.assert_nothing_to_keep("!?")

    def test_g2_non_ascii_only_title_is_an_error(self):
        self.assert_nothing_to_keep("日本")


if __name__ == "__main__":
    unittest.main()
