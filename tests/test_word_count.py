import unittest
from textkit import word_count


class WordCountTest(unittest.TestCase):
    def test_ac1_counts_words(self):
        self.assertEqual(word_count("hello big world"), 3)

    def test_ac1_empty(self):
        self.assertEqual(word_count(""), 0)

    def test_ac2_dash_on_its_own_is_not_counted(self):
        for dash in ("-", "\u2013", "\u2014", "--"):
            with self.subTest(dash=dash):
                self.assertEqual(word_count(f"red {dash} green"), 2)

    def test_ac2_dash_at_start_or_end_is_not_counted(self):
        self.assertEqual(word_count("- red green -"), 2)

    def test_ac2_only_dashes(self):
        self.assertEqual(word_count("- \u2014"), 0)

    def test_ac2_dash_joined_to_other_characters_is_part_of_the_word(self):
        self.assertEqual(word_count("a well-known -5 wait-"), 4)

    def test_ac1_other_symbols_on_their_own_are_counted(self):
        for symbol in ("&", "+", "\u2212"):
            with self.subTest(symbol=symbol):
                self.assertEqual(word_count(f"red {symbol} green"), 3)
