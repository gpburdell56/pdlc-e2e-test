import unittest
from textkit import _title_groups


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


if __name__ == "__main__":
    unittest.main()
