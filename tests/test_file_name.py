import unittest
from textkit import file_name


class FileNameTest(unittest.TestCase):
    def test_ac1_letter_case_is_kept(self):
        self.assertEqual(file_name("Hello"), "Hello")

    def test_ac1_space_becomes_one_underscore(self):
        self.assertEqual(file_name("Hello World"), "Hello_World")

    def test_ac1_run_of_other_characters_becomes_one_underscore(self):
        self.assertEqual(file_name("Q3 Report: Sales/Costs -- Final!"), "Q3_Report_Sales_Costs_Final")

    def test_ac1_no_underscore_at_start_or_end(self):
        self.assertEqual(file_name("  ...Hello World!  "), "Hello_World")

    def test_ac1_accents_are_kept(self):
        self.assertEqual(file_name("Caf\u00e9 Noir"), "Caf\u00e9_Noir")

    def test_ac1_base_letter_plus_combining_accent_gives_nfc(self):
        self.assertEqual(file_name("Cafe\u0301 Noir"), "Caf\u00e9_Noir")


if __name__ == "__main__":
    unittest.main()
