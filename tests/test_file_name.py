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

    def test_ac2_exactly_50_characters_with_underscores_is_kept(self):
        title = "A" * 24 + " " + "B" * 25
        self.assertEqual(file_name(title), "A" * 24 + "_" + "B" * 25)

    def test_ac2_51_characters_drops_the_last_group(self):
        title = "A" * 24 + " " + "B" * 26
        self.assertEqual(file_name(title), "A" * 24)

    def test_ac2_first_group_longer_than_50_is_cut_inside_it(self):
        self.assertEqual(file_name("A" * 60 + " B"), "A" * 50)

    def test_ac3_rejects_title_with_no_letters_or_digits(self):
        for title in ["", "   ", "?!-- ...", "\u0301\u0308"]:
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, r"^No File name for this Title:"):
                    file_name(title)


if __name__ == "__main__":
    unittest.main()
