import unittest
from textkit.file_name import safe_file_name


class SafeFileNameTest(unittest.TestCase):
    def test_ac1_words_joined_by_underscores_case_kept(self):
        self.assertEqual(safe_file_name("Q3 Report"), "Q3_Report")

    def test_ac1_accents_folded_and_symbols_dropped(self):
        self.assertEqual(safe_file_name("Café Menü!"), "Cafe_Menu")

    def test_ac1_long_title_is_cut_after_a_whole_word(self):
        title = "The Quarterly Report on Regional Sales and Marketing Performance"
        self.assertEqual(safe_file_name(title), "The_Quarterly_Report_on_Regional_Sales_and")

    def test_ac6_nothing_to_keep_is_an_error(self):
        with self.assertRaises(ValueError) as caught:
            safe_file_name("日本")
        self.assertEqual(str(caught.exception), "title has no ASCII letters or digits: '日本'")


if __name__ == "__main__":
    unittest.main()
