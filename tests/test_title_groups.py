import unittest
from textkit import _join_within, _title_groups


class TitleGroupsTest(unittest.TestCase):
    def test_g1_groups_in_order(self):
        self.assertEqual(_title_groups("Hello,  -- World 2026!"), ["Hello", "World", "2026"])

    def test_g1_letter_case_is_kept(self):
        self.assertEqual(_title_groups("HeLLo wOrld"), ["HeLLo", "wOrld"])

    def test_g1_normalised_to_nfc(self):
        self.assertEqual(_title_groups("Cafe\u0301 Noir"), ["Caf\u00e9", "Noir"])

    def test_g1_marks_stay_with_the_letter_before_them(self):
        self.assertEqual(_title_groups("\u0939\u093f\u0902\u0926\u0940"), ["\u0939\u093f\u0902\u0926\u0940"])

    def test_g1_mark_with_no_letter_before_it_belongs_to_no_group(self):
        self.assertEqual(_title_groups("\u0301abc \u0301"), ["abc"])

    def test_g1_script_without_case_is_kept(self):
        self.assertEqual(_title_groups("\u65e5\u672c \u6587\u5316"), ["\u65e5\u672c", "\u6587\u5316"])

    def test_g1_empty_list_for_no_letters_or_digits(self):
        for text in ["", "   ", "?!-- ...", "\u0301\u0308"]:
            with self.subTest(text=text):
                self.assertEqual(_title_groups(text), [])


class JoinWithinTest(unittest.TestCase):
    def test_g2_joins_groups_with_the_separator(self):
        self.assertEqual(_join_within(["Hello", "World"], "_"), "Hello_World")

    def test_g2_exactly_50_characters_keeps_every_group(self):
        groups = ["a" * 24, "b" * 25]
        self.assertEqual(_join_within(groups, "-"), "a" * 24 + "-" + "b" * 25)

    def test_g2_51_characters_drops_the_last_group(self):
        groups = ["a" * 24, "b" * 26]
        self.assertEqual(_join_within(groups, "-"), "a" * 24)

    def test_g2_no_separator_at_the_end(self):
        groups = ["a" * 49, "b"]
        self.assertEqual(_join_within(groups, "_"), "a" * 49)

    def test_g2_group_with_marks_kept_whole(self):
        groups = ["a" * 45, "e\u0301\u0301\u0301"]
        self.assertEqual(_join_within(groups, "-"), "a" * 45 + "-e\u0301\u0301\u0301")

    def test_g2_group_with_marks_dropped_whole(self):
        groups = ["a" * 45, "e\u0301\u0301\u0301\u0301"]
        self.assertEqual(_join_within(groups, "-"), "a" * 45)

    def test_g3_first_group_longer_than_50_is_cut_at_50(self):
        self.assertEqual(_join_within(["a" * 60, "b"], "-"), "a" * 50)

    def test_g3_cut_does_not_part_a_letter_from_its_marks(self):
        group = "a" * 49 + "e\u0301\u0301" + "a" * 5
        self.assertEqual(_join_within([group], "-"), "a" * 49)

    def test_g3_letter_with_more_than_49_marks_gives_first_50_characters(self):
        group = "e" + "\u0301" * 60
        self.assertEqual(_join_within([group], "-"), group[:50])


if __name__ == "__main__":
    unittest.main()
