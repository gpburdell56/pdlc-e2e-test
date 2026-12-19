import unittest
from textkit import safe_filename


class JoinRunsTest(unittest.TestCase):
    """AC1 — Runs from the Title joined by underscores, then the extension."""

    def test_ac1_runs_joined_by_underscores_in_their_case(self):
        self.assertEqual(safe_filename("Café: Hello, World!"), "Cafe_Hello_World")

    def test_ac1_extension_appended_as_given(self):
        self.assertEqual(safe_filename("Café: Hello, World!", extension=".md"), "Cafe_Hello_World.md")

    def test_ac1_no_existing_names_gives_plain_name(self):
        self.assertEqual(safe_filename("Notes", []), "Notes")

    def test_ac1_other_existing_names_do_not_change_the_result(self):
        self.assertEqual(safe_filename("Notes", ["other.md", "notes.txt"], extension=".md"), "Notes.md")

    def test_ac1_separators_give_one_underscore(self):
        self.assertEqual(safe_filename("  a -_/ b  "), "a_b")


class EmptyTitleTest(unittest.TestCase):
    """AC6 — A Title with nothing usable raises ValueError."""

    def test_ac6_nothing_usable_raises_with_title(self):
        for title in ["", "   ", "!!!", "日本"]:
            with self.subTest(title=title):
                message = "title has no letters or digits that can appear in a file name: " + repr(title)
                with self.assertRaises(ValueError) as caught:
                    safe_filename(title)
                self.assertEqual(str(caught.exception), message)


class WrongTypeTest(unittest.TestCase):
    """AC7 — Arguments of the wrong type raise TypeError."""

    def test_ac7_title_not_str(self):
        with self.assertRaisesRegex(TypeError, r"^title must be a str, not int$"):
            safe_filename(123)

    def test_ac7_existing_bare_str(self):
        with self.assertRaisesRegex(TypeError, r"^existing must be an iterable of str, not str$"):
            safe_filename("report", "report.md")

    def test_ac7_existing_not_iterable(self):
        for value, name in [(None, "NoneType"), (5, "int")]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(TypeError, rf"^existing must be an iterable of str, not {name}$"):
                    safe_filename("report", value)

    def test_ac7_existing_holds_non_str(self):
        with self.assertRaisesRegex(TypeError, r"^existing must hold only str, not int$"):
            safe_filename("report", ["a.md", 3])

    def test_ac7_extension_not_str(self):
        with self.assertRaisesRegex(TypeError, r"^extension must be a str, not NoneType$"):
            safe_filename("report", extension=None)

    def test_ac7_bad_max_length_rejected_as_name_cleaner_says(self):
        with self.assertRaisesRegex(TypeError, r"^max_length must be an int or None, not str$"):
            safe_filename("report", max_length="50")

    def test_ac7_max_length_value_error(self):
        with self.assertRaisesRegex(ValueError, r"^max_length must be at least 1, not 0$"):
            safe_filename("report", max_length=0)

    def test_ac7_arguments_checked_before_title_content(self):
        cases = [
            (("!!!", "a.md"), {}, TypeError, r"^existing must be an iterable of str, not str$"),
            (("!!!", [1]), {}, TypeError, r"^existing must hold only str, not int$"),
            (("!!!",), {"extension": None}, TypeError, r"^extension must be a str, not NoneType$"),
            (("!!!",), {"max_length": 0}, ValueError, r"^max_length must be at least 1, not 0$"),
        ]
        for args, kwargs, error, message in cases:
            with self.subTest(args=args, kwargs=kwargs):
                with self.assertRaisesRegex(error, message):
                    safe_filename(*args, **kwargs)

    def test_ac7_generator_works_as_existing(self):
        names = (name for name in ["Report.md"])
        self.assertEqual(safe_filename("Notes", names, extension=".md"), "Notes.md")


class BadExtensionTest(unittest.TestCase):
    """AC8 — An extension must be empty or a dot followed by letters and digits."""

    def test_ac8_bad_extensions_raise_with_repr(self):
        for value in ["md", ".", ".m/d", ".md ", "..md", ".md.", "/../x", ".é"]:
            with self.subTest(value=value):
                message = "extension must be empty or a dot followed by ASCII letters and digits, not " + repr(value)
                with self.assertRaises(ValueError) as caught:
                    safe_filename("report", extension=value)
                self.assertEqual(str(caught.exception), message)

    def test_ac8_good_extensions_accepted(self):
        for value, expected in [("", "report"), (".md", "report.md"), (".TXT", "report.TXT"), (".tar.gz", "report.tar.gz")]:
            with self.subTest(value=value):
                self.assertEqual(safe_filename("report", extension=value), expected)

    def test_ac8_extension_checked_before_title_content(self):
        with self.assertRaisesRegex(ValueError, r"^extension must be empty"):
            safe_filename("!!!", extension="md")


class ClashSuffixTest(unittest.TestCase):
    """AC2 — A taken File name gets the first free suffix."""

    def test_ac2_taken_name_gets_suffix_2(self):
        self.assertEqual(safe_filename("report", ["report.md"], extension=".md"), "report_2.md")

    def test_ac2_case_insensitive_match(self):
        self.assertEqual(safe_filename("report", ["Report.md"], extension=".md"), "report_2.md")
        self.assertEqual(safe_filename("Report", ["REPORT"]), "Report_2")

    def test_ac2_first_free_suffix_wins(self):
        existing = ["report.md", "report_2.md", "REPORT_3.md", "report_5.md"]
        self.assertEqual(safe_filename("report", existing, extension=".md"), "report_4.md")

    def test_ac2_other_extension_does_not_match(self):
        self.assertEqual(safe_filename("report", ["report.txt"], extension=".md"), "report.md")

    def test_ac2_no_extension_does_not_match_name_with_extension(self):
        self.assertEqual(safe_filename("report", ["report.md"]), "report")

    def test_ac2_title_already_ending_in_2(self):
        self.assertEqual(safe_filename("report 2", ["report_2.md"], extension=".md"), "report_2_2.md")

    def test_ac2_generator_existing_read_once(self):
        names = (name for name in ["report.md", "report_2.md"])
        self.assertEqual(safe_filename("report", names, extension=".md"), "report_3.md")


class ReservedNameTest(unittest.TestCase):
    """AC3 — Names Windows reserves count as taken."""

    def test_ac3_con_with_extension_gets_suffix(self):
        self.assertEqual(safe_filename("Con", extension=".txt"), "Con_2.txt")

    def test_ac3_reserved_names_in_any_case_get_suffix(self):
        for title in ["Con", "nul", "COM1", "lpt9", "Prn", "aux", "com9", "LPT1"]:
            with self.subTest(title=title):
                self.assertEqual(safe_filename(title), title + "_2")

    def test_ac3_reserved_without_extension_gets_suffix(self):
        self.assertEqual(safe_filename("nul"), "nul_2")

    def test_ac3_reserved_and_suffix_taken_moves_on(self):
        self.assertEqual(safe_filename("Con", ["con_2.txt"], extension=".txt"), "Con_3.txt")

    def test_ac3_names_that_only_start_with_reserved_are_free(self):
        for title in ["Console", "com10", "lpt0", "com", "nul 1"]:
            with self.subTest(title=title):
                self.assertEqual(safe_filename(title), title.replace(" ", "_"))


class LengthCapTest(unittest.TestCase):
    """AC4 — The whole File name fits the maximum length."""

    def test_ac4_default_cap_is_50_with_extension(self):
        title = " ".join(["word"] * 20)
        result = safe_filename(title, extension=".md")
        self.assertEqual(result, "_".join(["word"] * 9) + ".md")
        self.assertLessEqual(len(result), 50)

    def test_ac4_default_cap_is_exactly_50(self):
        # "a" * 47 + ".md" is 50 characters: kept whole; one more is cut
        self.assertEqual(safe_filename("a" * 47, extension=".md"), "a" * 47 + ".md")
        self.assertEqual(safe_filename("a" * 48, extension=".md"), "a" * 47 + ".md")

    def test_ac4_suffix_counts_in_the_cap(self):
        existing = ["ab_cd.md"]
        self.assertEqual(safe_filename("ab cd", existing, extension=".md", max_length=8), "ab_2.md")

    def test_ac4_given_max_length(self):
        self.assertEqual(safe_filename("ab cd ef", max_length=5), "ab_cd")

    def test_ac4_exact_fit_kept(self):
        self.assertEqual(safe_filename("ab cd", extension=".md", max_length=8), "ab_cd.md")

    def test_ac4_long_first_run_cut_to_room(self):
        self.assertEqual(safe_filename("Abcdefghij", extension=".md", max_length=7), "Abcd.md")

    def test_ac4_shorter_stem_with_longer_suffix(self):
        # room is 5 for no suffix, 3 for _2.._9 and 2 for _10
        existing = ["abcd.md"] + [f"abc_{n}.md" for n in range(2, 10)]
        self.assertEqual(safe_filename("abcd", existing, extension=".md", max_length=8), "ab_10.md")

    def test_ac4_reserved_name_cut_to_fit_suffix(self):
        self.assertEqual(safe_filename("Con", max_length=3), "C_2")

    def test_ac4_none_never_shortens(self):
        title = " ".join(["word"] * 30)
        self.assertEqual(safe_filename(title, extension=".md", max_length=None), "_".join(["word"] * 30) + ".md")

    def test_ac4_results_never_longer_than_max_length(self):
        titles = ["Hello World", "a b c d e f g", "Supercalifragilistic", "x"]
        for title in titles:
            for max_length in range(6, 30):  # 6 leaves room for "_2" and ".md" (AC5 covers less)
                for existing in ([], [safe_filename(title, extension=".md", max_length=max_length)]):
                    with self.subTest(title=title, max_length=max_length, existing=existing):
                        result = safe_filename(title, existing, extension=".md", max_length=max_length)
                        self.assertLessEqual(len(result), max_length)
                        self.assertNotIn(result.casefold(), [e.casefold() for e in existing])


class NoRoomTest(unittest.TestCase):
    """AC5 — No room for a File name raises ValueError."""

    def test_ac5_extension_leaves_no_room(self):
        with self.assertRaisesRegex(ValueError, r"^no free file name fits in max_length 3$"):
            safe_filename("report", extension=".md", max_length=3)

    def test_ac5_suffix_leaves_no_room(self):
        # "ab.md" fits in 5, but "_2" leaves -1 for the runs
        with self.assertRaisesRegex(ValueError, r"^no free file name fits in max_length 5$"):
            safe_filename("ab", ["ab.md"], extension=".md", max_length=5)

    def test_ac5_no_room_on_a_later_suffix(self):
        # "_2" to "_9" leave 1 character and are taken; "_10" leaves 0
        existing = ["ab"] + [f"a_{n}" for n in range(2, 10)]
        with self.assertRaisesRegex(ValueError, r"^no free file name fits in max_length 3$"):
            safe_filename("ab", existing, max_length=3)

    def test_ac5_one_character_of_room_is_enough(self):
        self.assertEqual(safe_filename("ab", ["ab.md"], extension=".md", max_length=6), "a_2.md")
        self.assertEqual(safe_filename("report", extension=".md", max_length=4), "r.md")
