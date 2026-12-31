import unittest
from textkit import file_name


class FileNameTest(unittest.TestCase):
    def test_002_ac1_ac2_keeps_case_and_joins_with_underscores(self):
        self.assertEqual(
            file_name("Q3 Report: M\u00fcller & S\u00f6hne", []),
            "Q3_Report_M\u00fcller_S\u00f6hne",
        )

    def test_002_ac1_keeps_accented_capitals(self):
        self.assertEqual(file_name("E\u0301COLE", []), "\u00c9COLE")

    def test_002_ac1_ac2_ends_long_name_between_words(self):
        title = "A" * 24 + " " + "B" * 25
        self.assertEqual(file_name(title, []), "A" * 24 + "_" + "B" * 25)
        self.assertEqual(file_name(title + "B", []), "A" * 24)

    def test_002_ac2_replaces_hyphens(self):
        self.assertEqual(file_name("Mother-in-Law", []), "Mother_in_Law")

    def test_002_ac3_gives_name_without_number_when_free(self):
        for existing_names in (
            [],
            ["Reports.pdf", "My Report", "Report_2"],
            [".gitignore", ".Report"],
        ):
            with self.subTest(existing_names=existing_names):
                self.assertEqual(file_name("Report", existing_names), "Report")

    def test_002_ac3_ac4_numbers_name_taken_with_any_extension(self):
        for existing_name in ("Report", "Report.pdf", "Report.tar.gz"):
            with self.subTest(existing_name=existing_name):
                self.assertEqual(file_name("Report", [existing_name]), "Report_2")

    def test_002_ac3_ac4_numbers_name_taken_in_other_letter_case(self):
        self.assertEqual(file_name("Report", ["REPORT.pdf"]), "Report_2")
        self.assertEqual(file_name("Stra\u00dfe", ["STRASSE"]), "Stra\u00dfe_2")

    def test_002_ac3_ac4_numbers_name_taken_in_other_stored_form(self):
        self.assertEqual(file_name("Caf\u00e9", ["Cafe\u0301.txt"]), "Caf\u00e9_2")
        self.assertEqual(file_name("Cafe\u0301", ["CAF\u00c9.txt"]), "Caf\u00e9_2")

    def test_002_ac4_gives_smallest_free_number(self):
        for existing_names, expected in (
            (["Report", "report_2.pdf"], "Report_3"),
            (["Report_4", "Report_2", "Report"], "Report_3"),
            (["Report"] + [f"Report_{n}" for n in range(2, 11)], "Report_11"),
        ):
            with self.subTest(existing_names=existing_names):
                self.assertEqual(file_name("Report", existing_names), expected)

    def test_002_ac4_adds_number_to_name_of_50_characters(self):
        self.assertEqual(file_name("A" * 50, ["A" * 50]), "A" * 50 + "_2")

    def test_002_ac3_ac4_accepts_names_from_an_iterator(self):
        self.assertEqual(
            file_name("Report", iter(["Report_2.pdf", "Report.pdf"])), "Report_3"
        )

    def test_002_ac5_ac4_numbers_reserved_name(self):
        reserved = ["CON", "PRN", "AUX", "NUL"]
        for device in ("COM", "LPT"):
            reserved += [device + digit for digit in "123456789\u00b9\u00b2\u00b3"]
        for name in reserved:
            for title in (name, name.lower(), name.capitalize()):
                with self.subTest(title=title):
                    self.assertEqual(file_name(title, []), title + "_2")

    def test_002_ac5_ac4_skips_taken_number_of_reserved_name(self):
        self.assertEqual(file_name("Con", ["con_2.txt"]), "Con_3")

    def test_002_ac5_keeps_name_that_only_resembles_a_reserved_one(self):
        for title in ("Console", "COM10", "COM0", "COM", "LPT\u2074"):
            with self.subTest(title=title):
                self.assertEqual(file_name(title, []), title)

    def test_002_ac6_rejects_title_with_no_letters_or_digits(self):
        for title in ("", "   ", "!?", "_", "\u00bd"):
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, "no letters or digits"):
                    file_name(title, [])

    def test_002_ac6_rejects_first_word_that_is_too_long(self):
        for title in ("A" * 51, "& " + "A" * 51 + " b"):
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError, "first word is too long: .* at most 50 characters"
                ):
                    file_name(title, [])
