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
