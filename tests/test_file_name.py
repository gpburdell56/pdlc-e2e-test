import unittest
from textkit import file_name


class FileNameTest(unittest.TestCase):
    def test_ac1_groups_joined_by_underscores(self):
        self.assertEqual(file_name("Hello World", []), "Hello_World")

    def test_ac1_runs_of_punctuation_and_spaces_give_one_underscore(self):
        self.assertEqual(
            file_name("Q3 Report,  -- Final!?", []), "Q3_Report_Final"
        )

    def test_ac1_no_underscore_at_start_or_end(self):
        self.assertEqual(file_name("  ...Hello World!!  ", []), "Hello_World")

    def test_ac1_case_and_accents_are_kept(self):
        self.assertEqual(file_name("Café ÜBER Straße", []), "Café_ÜBER_Straße")

    def test_ac1_decomposed_accent_gives_composed_form(self):
        self.assertEqual(file_name("Cafe\u0301", []), "Caf\u00e9")

    def test_ac1_unrelated_existing_names_do_not_change_it(self):
        self.assertEqual(
            file_name("Hello World", ["Notes", "Hello_World_Old"]), "Hello_World"
        )


if __name__ == "__main__":
    unittest.main()
