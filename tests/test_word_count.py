import unittest
from textkit import word_count


class WordCountTest(unittest.TestCase):
    def test_003_ac1_counts_words(self):
        self.assertEqual(word_count("hello big world"), 3)

    def test_003_ac1_empty(self):
        self.assertEqual(word_count(""), 0)

    def test_003_ac1_any_whitespace_sets_words_apart(self):
        self.assertEqual(word_count("hello\nbig\tworld"), 3)

    def test_003_ac2_leaves_out_a_dash_on_its_own(self):
        for dash in ("-", "\u2011", "\u2013", "\u2014", "--"):
            with self.subTest(dash=dash):
                self.assertEqual(word_count(f"red {dash} green"), 2)

    def test_003_ac2_leaves_out_a_dash_at_either_end(self):
        self.assertEqual(word_count("- red green -"), 2)

    def test_003_ac2_only_dashes_give_zero(self):
        self.assertEqual(word_count("- \u2014"), 0)

    def test_003_ac1_counts_a_word_that_contains_a_dash(self):
        self.assertEqual(word_count("a well-known -5 wait-"), 4)

    def test_003_ac1_counts_other_symbols_on_their_own(self):
        self.assertEqual(word_count("red & green \u2212 blue"), 5)
