import unittest
from textkit import _title_groups


class TitleGroupsTest(unittest.TestCase):
    def test_g1_plain_words(self):
        self.assertEqual(_title_groups("Hello World"), ["Hello", "World"])

    def test_g1_runs_of_punctuation_and_spaces_separate(self):
        self.assertEqual(
            _title_groups("  ...Hello,  -- World!?  Again  "),
            ["Hello", "World", "Again"],
        )

    def test_g1_digits_are_kept(self):
        self.assertEqual(
            _title_groups("Top 10 Tips for 2026"),
            ["Top", "10", "Tips", "for", "2026"],
        )

    def test_g1_case_is_kept(self):
        self.assertEqual(_title_groups("HeLLo WORLD"), ["HeLLo", "WORLD"])

    def test_g1_letters_from_other_scripts_are_kept(self):
        self.assertEqual(_title_groups("Café Ünïcode"), ["Café", "Ünïcode"])
        self.assertEqual(_title_groups("Привет мир"), ["Привет", "мир"])

    def test_g1_accent_mark_stays_with_letter_without_composed_form(self):
        self.assertEqual(_title_groups("q\u0301x"), ["q\u0301x"])

    def test_g1_accent_mark_not_after_letter_separates(self):
        self.assertEqual(_title_groups("ab \u0301cd"), ["ab", "cd"])
        self.assertEqual(_title_groups("\u0301ab"), ["ab"])

    def test_g1_no_letters_or_digits_gives_no_groups(self):
        self.assertEqual(_title_groups(""), [])
        self.assertEqual(_title_groups("   \t "), [])
        self.assertEqual(_title_groups("!?-- ..."), [])
        self.assertEqual(_title_groups("\u0301\u0308"), [])

    def test_g2_decomposed_accent_gives_same_groups_in_composed_form(self):
        self.assertEqual(_title_groups("Cafe\u0301 Bar"), _title_groups("Café Bar"))
        self.assertEqual(_title_groups("Cafe\u0301 Bar"), ["Caf\u00e9", "Bar"])


if __name__ == "__main__":
    unittest.main()
