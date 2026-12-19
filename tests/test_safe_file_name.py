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

    def test_ac2_extension_without_dot(self):
        self.assertEqual(safe_file_name("Q3 Report", extension="pdf"), "Q3_Report.pdf")

    def test_ac2_extension_with_leading_dot(self):
        self.assertEqual(safe_file_name("Q3 Report", extension=".pdf"), "Q3_Report.pdf")

    def test_ac2_extension_case_is_kept(self):
        self.assertEqual(safe_file_name("Q3 Report", extension="PDF"), "Q3_Report.PDF")

    def test_ac2_extension_does_not_count_toward_the_limit(self):
        title = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota"
        self.assertEqual(
            safe_file_name(title, extension="pdf"),
            "Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_Iota.pdf",
        )

    def assert_bad_extension(self, extension):
        with self.assertRaises(ValueError) as caught:
            safe_file_name("Q3 Report", extension=extension)
        self.assertEqual(
            str(caught.exception), f"extension must be ASCII letters and digits: {extension!r}"
        )

    def test_ac3_multi_part_extension_is_an_error(self):
        self.assert_bad_extension("tar.gz")

    def test_ac3_dot_alone_is_an_error(self):
        self.assert_bad_extension(".")

    def test_ac3_extension_with_space_is_an_error(self):
        self.assert_bad_extension("p df")

    def test_ac3_two_leading_dots_is_an_error(self):
        self.assert_bad_extension("..pdf")

    def test_ac3_non_ascii_extension_is_an_error(self):
        self.assert_bad_extension("é")

    def test_ac4_taken_base_name_gets_suffix_2(self):
        self.assertEqual(safe_file_name("Q3 Report", ["Q3_Report"]), "Q3_Report_2")

    def test_ac4_lowest_free_suffix_after_several_taken(self):
        taken = ["Q3_Report", "Q3_Report_2", "Q3_Report_3"]
        self.assertEqual(safe_file_name("Q3 Report", taken), "Q3_Report_4")

    def test_ac4_a_gap_is_filled_first(self):
        taken = ["Q3_Report", "Q3_Report_3"]
        self.assertEqual(safe_file_name("Q3 Report", taken), "Q3_Report_2")

    def test_ac4_clash_ignores_case(self):
        self.assertEqual(
            safe_file_name("Q3 Report", ["q3_report.PDF"], extension="pdf"), "Q3_Report_2.pdf"
        )

    def test_ac4_existing_name_with_another_extension_does_not_clash(self):
        self.assertEqual(
            safe_file_name("Q3 Report", ["Q3_Report.docx"], extension="pdf"), "Q3_Report.pdf"
        )

    def test_ac4_existing_name_without_extension_does_not_clash(self):
        self.assertEqual(safe_file_name("Q3 Report", ["Q3_Report"], extension="pdf"), "Q3_Report.pdf")

    def test_ac4_existing_names_as_a_set(self):
        self.assertEqual(safe_file_name("Q3 Report", {"Q3_Report", "Q3_Report_2"}), "Q3_Report_3")

    def test_ac4_existing_names_as_a_generator(self):
        names = (name for name in ["Q3_Report", "Q3_Report_2"])
        self.assertEqual(safe_file_name("Q3 Report", names), "Q3_Report_3")

    def test_ac5_name_of_exactly_50_characters_is_kept_whole(self):
        title = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota"
        self.assertEqual(safe_file_name(title), "Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_Iota")

    def test_ac5_suffix_makes_room_by_cutting_a_whole_word(self):
        title = "Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota"
        taken = ["Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_Iota"]
        self.assertEqual(
            safe_file_name(title, taken), "Alpha_Beta_Gamma_Delta_Epsilon_Zeta_Eta_Theta_2"
        )

    def test_ac5_long_single_word_is_cut_to_fit_the_suffix(self):
        self.assertEqual(safe_file_name("A" * 60, ["A" * 50]), "A" * 48 + "_2")

    def test_safe_file_name_is_exported_from_textkit(self):
        import textkit

        self.assertIn("safe_file_name", textkit.__all__)
        self.assertIs(textkit.safe_file_name, safe_file_name)


if __name__ == "__main__":
    unittest.main()
