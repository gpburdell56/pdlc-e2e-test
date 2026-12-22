import tempfile
import unittest
from pathlib import Path

from textkit import file_name


class FileNameTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_ac1_keeps_letter_case_and_joins_with_underscores(self):
        self.assertEqual(
            file_name("Annual Report: Q3/2026", self.folder), "Annual_Report_Q3_2026"
        )

    def test_ac1_keeps_letters_of_every_language(self):
        self.assertEqual(file_name("Été 日本語", self.folder), "Été_日本語")

    def test_ac2_keeps_name_of_exactly_50(self):
        title = "a" * 20 + " " + "b" * 29
        self.assertEqual(file_name(title, self.folder), "a" * 20 + "_" + "b" * 29)

    def test_ac2_cuts_long_title_at_last_underscore_that_fits(self):
        title = "a" * 20 + " " + "b" * 20 + " " + "c" * 20
        self.assertEqual(file_name(title, self.folder), "a" * 20 + "_" + "b" * 20)

    def test_ac2_cuts_unbroken_title_at_50(self):
        self.assertEqual(file_name("a" * 51, self.folder), "a" * 50)

    def test_ac3_refuses_title_with_no_letters_or_digits(self):
        message = "^No File Name for this Title:.*no letters or digits"
        for title in ("", "   ", "?!_-", "\u0301"):
            with self.subTest(title=title):
                with self.assertRaisesRegex(ValueError, message):
                    file_name(title, self.folder)

    def add_files(self, *names):
        for name in names:
            (self.folder / name).touch()

    def test_ac2_number_does_not_count_towards_50(self):
        self.add_files("a" * 50 + ".pdf")
        self.assertEqual(file_name("a" * 60, self.folder), "a" * 50 + "_2")

    def test_ac4_file_with_any_extension_or_none_takes_the_name(self):
        for index, extension in enumerate(("", ".pdf", ".tar.gz")):
            with self.subTest(extension=extension):
                self.add_files(f"Report{index}{extension}")
                self.assertEqual(
                    file_name(f"Report{index}", self.folder), f"Report{index}_2"
                )

    def test_ac4_subfolder_takes_the_name(self):
        (self.folder / "Report").mkdir()
        self.assertEqual(file_name("Report", self.folder), "Report_2")

    def test_ac4_other_names_leave_the_name_free(self):
        self.add_files("Reports.pdf", "My_Report.pdf", "Report_2.pdf")
        self.assertEqual(file_name("Report", self.folder), "Report")

    def test_ac4_gives_the_lowest_free_number(self):
        self.add_files("Report.pdf", "Report_2.txt", "Report_3", "Report_5.pdf")
        self.assertEqual(file_name("Report", self.folder), "Report_4")

    def test_ac5_letter_case_does_not_make_a_name_free(self):
        self.add_files("REPORT.pdf")
        self.assertEqual(file_name("Report", self.folder), "Report_2")

    def test_ac5_stored_accents_do_not_make_a_name_free(self):
        self.add_files("Cafe\u0301.pdf", "Th\u00e9.pdf")
        self.assertEqual(file_name("Caf\u00e9", self.folder), "Caf\u00e9_2")
        self.assertEqual(file_name("The\u0301", self.folder), "Th\u00e9_2")

    def test_ac5_letter_case_and_stored_accents_together(self):
        self.add_files("CAFE\u0301.pdf")
        self.assertEqual(file_name("caf\u00e9", self.folder), "caf\u00e9_2")

    def test_ac5_order_of_stored_accents_does_not_make_a_name_free(self):
        # Lower-casing turns U+0345 into a letter, which fixes the order of marks.
        self.add_files("\u03b1\u0345\u0301.pdf")
        self.assertEqual(file_name("\u1fb4", self.folder), "\u1fb4_2")

    def test_ac5_names_with_a_number_are_compared_the_same_way(self):
        self.add_files("caf\u00e9.pdf", "CAFE\u0301_2.pdf")
        self.assertEqual(file_name("Caf\u00e9", self.folder), "Caf\u00e9_3")

    def test_ac6_reserved_name_gets_a_number(self):
        reserved = ("CON", "PRN", "AUX", "NUL", "COM1", "COM9", "LPT1", "LPT9")
        superscripts = ("COM\u00b9", "COM\u00b2", "COM\u00b3", "LPT\u00b9", "LPT\u00b3")
        for name in reserved + superscripts:
            for title in (name, name.lower(), name.capitalize()):
                with self.subTest(title=title):
                    self.assertEqual(file_name(title, self.folder), f"{title}_2")

    def test_ac6_reserved_name_skips_taken_numbers(self):
        self.add_files("con_2.txt")
        self.assertEqual(file_name("CON", self.folder), "CON_3")

    def test_ac6_names_like_reserved_ones_stay_free(self):
        for title in ("COM", "COM0", "COM10", "Console"):
            with self.subTest(title=title):
                self.assertEqual(file_name(title, self.folder), title)

    def test_ac7_missing_folder_gives_an_error(self):
        with self.assertRaises(FileNotFoundError):
            file_name("Report", self.folder / "missing")

    def test_ac7_file_in_place_of_folder_gives_an_error(self):
        self.add_files("notes.txt")
        with self.assertRaises(OSError):
            file_name("Report", self.folder / "notes.txt")
