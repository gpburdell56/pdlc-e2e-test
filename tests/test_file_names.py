import unittest

from textkit import file_name


class FileNameTest(unittest.TestCase):
    def test_ac1_title_becomes_file_name(self):
        self.assertEqual(file_name("Hello World"), "Hello_World")

    def test_ac1_keeps_case_and_accents(self):
        self.assertEqual(file_name("Caf\u00e9 McKay REPORT"), "Caf\u00e9_McKay_REPORT")

    def test_ac1_no_underscore_at_start_or_end(self):
        self.assertEqual(file_name("  --Q3 Plan!--  "), "Q3_Plan")

    def test_ac1_collapses_separators_including_underscores(self):
        self.assertEqual(file_name("a __ -- b"), "a_b")

    def test_ac1_combining_accent_reads_as_one_letter(self):
        self.assertEqual(file_name("Cafe\u0301"), "Caf\u00e9")

    def test_ac1_exactly_50_characters_kept(self):
        title = "a" * 24 + " " + "b" * 25
        self.assertEqual(file_name(title), "a" * 24 + "_" + "b" * 25)

    def test_ac6_empty_title_rejected(self):
        with self.assertRaises(ValueError) as caught:
            file_name("")
        self.assertEqual(
            str(caught.exception), "title has no letters or digits: ''"
        )

    def test_ac6_whitespace_and_punctuation_titles_rejected(self):
        for title in ["   ", "!!!", "_-_", "\u0301"]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError) as caught:
                    file_name(title)
                self.assertEqual(
                    str(caught.exception),
                    f"title has no letters or digits: {title!r}",
                )

    def test_ac2_long_title_cut_back_to_whole_runs(self):
        title = "a" * 24 + " " + "b" * 25 + " c"
        self.assertEqual(file_name(title), "a" * 24 + "_" + "b" * 25)

    def test_ac2_over_long_first_run_cut_to_50(self):
        self.assertEqual(file_name("X" * 60 + " tail"), "X" * 50)

    def test_ac2_length_counted_after_nfc(self):
        title = ("Cafe\u0301" + " ") * 12
        result = file_name(title)
        self.assertEqual(result, "_".join(["Caf\u00e9"] * 10))
        self.assertLessEqual(len(result), 50)
