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
