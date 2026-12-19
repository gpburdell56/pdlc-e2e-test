import unittest
from textkit import safe_filename


class SafeFilenameTest(unittest.TestCase):
    def test_ac1_title_becomes_file_name_with_case_kept(self):
        self.assertEqual(safe_filename("Quarterly Report", []), "Quarterly_Report")

    def test_ac1_runs_are_joined_by_single_underscores(self):
        self.assertEqual(safe_filename("a -- b__c", []), "a_b_c")

    def test_ac1_no_underscore_at_start_or_end(self):
        self.assertEqual(safe_filename("  --Hi there!--  ", []), "Hi_there")

    def test_ac1_accents_are_removed(self):
        self.assertEqual(safe_filename("Crème Brûlée", []), "Creme_Brulee")

    def test_ac7_non_str_title_is_rejected_naming_its_type(self):
        for value, type_name in [(None, "NoneType"), (b"abc", "bytes"), (42, "int")]:
            with self.subTest(title=value):
                with self.assertRaisesRegex(TypeError, f"title must be a str, not {type_name}$"):
                    safe_filename(value, [])

    def test_ac7_str_or_bytes_as_existing_names_is_rejected(self):
        for value, type_name in [("Report.pdf", "str"), (b"Report.pdf", "bytes")]:
            with self.subTest(existing_names=value):
                with self.assertRaisesRegex(
                    TypeError, f"existing_names must be an iterable of str, not {type_name}$"
                ):
                    safe_filename("Report", value)

    def test_ac7_non_iterable_existing_names_is_rejected_naming_its_type(self):
        for value, type_name in [(None, "NoneType"), (42, "int")]:
            with self.subTest(existing_names=value):
                with self.assertRaisesRegex(
                    TypeError, f"existing_names must be an iterable of str, not {type_name}$"
                ):
                    safe_filename("Report", value)

    def test_ac7_non_str_inside_existing_names_is_rejected_naming_its_type(self):
        for value, type_name in [(None, "NoneType"), (b"Report", "bytes"), (7, "int")]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    TypeError, f"existing_names must hold only str, not {type_name}$"
                ):
                    safe_filename("Report", ["a.txt", value])

    def test_ac7_existing_names_may_be_any_iterable_including_a_generator(self):
        names = (name for name in ["Other.txt"])
        self.assertEqual(safe_filename("Report", names), "Report")
        self.assertEqual(safe_filename("Report", ("Other.txt",)), "Report")
        self.assertEqual(safe_filename("Report", {"Other.txt"}), "Report")

    def test_ac3_extension_is_added_with_one_dot_case_kept(self):
        for extension, expected in [
            ("pdf", "Report.pdf"),
            (".pdf", "Report.pdf"),
            (".PDF", "Report.PDF"),
            ("mp4", "Report.mp4"),
        ]:
            with self.subTest(extension=extension):
                self.assertEqual(safe_filename("Report", [], extension), expected)

    def test_ac3_default_extension_adds_nothing(self):
        self.assertEqual(safe_filename("Report", []), "Report")
        self.assertEqual(safe_filename("Report", [], extension=""), "Report")

    def test_ac3_malformed_extension_is_rejected_showing_its_repr(self):
        for extension in [".", ".tar.gz", "p d f", "pdf!", "é", "..pdf"]:
            with self.subTest(extension=extension):
                with self.assertRaisesRegex(ValueError, "extension") as cm:
                    safe_filename("Report", [], extension)
                self.assertIn(repr(extension), str(cm.exception))

    def test_ac3_non_str_extension_is_rejected_naming_its_type(self):
        for value, type_name in [(None, "NoneType"), (b"pdf", "bytes")]:
            with self.subTest(extension=value):
                with self.assertRaisesRegex(
                    TypeError, f"extension must be a str, not {type_name}$"
                ):
                    safe_filename("Report", [], value)

    def test_ac5_title_without_usable_characters_is_rejected_showing_it(self):
        for title in ["", "   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError, "no letters or digits that can make a file name"
                ) as cm:
                    safe_filename(title, [])
                self.assertIn(repr(title), str(cm.exception))

    def test_ac5_message_shows_the_title_as_given(self):
        # NFKD turns "…" into "...": the message must show the Title as passed.
        with self.assertRaisesRegex(ValueError, "letters or digits") as cm:
            safe_filename("…", [])
        self.assertIn(repr("…"), str(cm.exception))

    def test_ac2_taken_name_gets_2(self):
        self.assertEqual(safe_filename("Report", ["Report.pdf"], ".pdf"), "Report_2.pdf")

    def test_ac2_plain_and_2_taken_gets_3(self):
        taken = ["Report.pdf", "Report_2.pdf"]
        self.assertEqual(safe_filename("Report", taken, ".pdf"), "Report_3.pdf")

    def test_ac2_lowest_free_number_fills_a_gap(self):
        taken = ["Report.pdf", "Report_3.pdf"]
        self.assertEqual(safe_filename("Report", taken, ".pdf"), "Report_2.pdf")

    def test_ac2_names_are_compared_without_regard_to_case(self):
        self.assertEqual(safe_filename("Report", ["report.PDF"], "pdf"), "Report_2.pdf")
        self.assertEqual(
            safe_filename("Report", ["REPORT.pdf", "report_2.PDF"], ".pdf"), "Report_3.pdf"
        )

    def test_ac2_same_stem_with_another_extension_does_not_block(self):
        self.assertEqual(safe_filename("Report", ["Report.txt"], ".pdf"), "Report.pdf")

    def test_ac2_title_ending_in_a_number(self):
        self.assertEqual(safe_filename("Report 2", []), "Report_2")
        self.assertEqual(safe_filename("Report 2", ["Report_2"]), "Report_2_2")

    def test_ac4_reserved_name_counts_as_taken(self):
        self.assertEqual(safe_filename("Con", []), "Con_2")
        self.assertEqual(safe_filename("lpt1", [], ".txt"), "lpt1_2.txt")

    def test_ac4_every_reserved_name_counts_as_taken(self):
        names = ["CON", "PRN", "AUX", "NUL"]
        names += [f"COM{i}" for i in range(1, 10)] + [f"LPT{i}" for i in range(1, 10)]
        for name in names:
            with self.subTest(name=name):
                self.assertEqual(safe_filename(name.lower(), []), name.lower() + "_2")

    def test_ac4_similar_names_are_not_reserved(self):
        for title in ["Console", "COM10", "COM0", "LPT", "Con Report"]:
            with self.subTest(title=title):
                self.assertNotRegex(safe_filename(title, []), "_2$")

    def test_ac4_reserved_name_whose_2_is_taken_gets_3(self):
        self.assertEqual(safe_filename("Con", ["con_2"]), "Con_3")

    def test_ac6_default_limit_is_50_including_the_extension(self):
        # "word" * 10 joined is 49 characters; with ".pdf" only 9 words fit in 50.
        name = safe_filename("word " * 10, [], ".pdf")
        self.assertEqual(name, "_".join(["word"] * 9) + ".pdf")
        self.assertEqual(len(name), 48)

    def test_ac6_name_of_exactly_the_limit_comes_back_whole(self):
        title = "a" * 44 + " b"  # stem "a"*44 + "_b" is 46, plus ".pdf" is 50
        self.assertEqual(safe_filename(title, [], ".pdf"), "a" * 44 + "_b.pdf")

    def test_ac6_long_title_is_cut_between_parts(self):
        self.assertEqual(
            safe_filename("Intro " + "x" * 60 + " end", []), "Intro"
        )

    def test_ac6_first_part_longer_than_limit_is_cut_at_the_limit(self):
        self.assertEqual(safe_filename("x" * 60, [], ".pdf"), "x" * 46 + ".pdf")

    def test_ac6_number_makes_the_stem_shorter_so_the_whole_name_fits(self):
        # The cut name is taken: with "_2" the stem must leave room for 2 more.
        title = "a" * 40 + " bbbbb"  # stem "a"*40 + "_bbbbb" is 46, + ".pdf" = 50
        first = safe_filename(title, [], ".pdf")
        self.assertEqual(first, "a" * 40 + "_bbbbb.pdf")
        second = safe_filename(title, [first], ".pdf")
        self.assertEqual(second, "a" * 40 + "_2.pdf")
        self.assertLessEqual(len(second), 50)

    def test_ac6_first_part_is_cut_shorter_to_make_room_for_the_number(self):
        title = "x" * 60
        taken = ["x" * 46 + ".pdf"]
        self.assertEqual(safe_filename(title, taken, ".pdf"), "x" * 44 + "_2.pdf")

    def test_ac6_number_is_checked_after_the_cut(self):
        # "x"*44 + "_2.pdf" is taken, so the next number is tried at its own cut.
        title = "x" * 60
        taken = ["x" * 46 + ".pdf", "x" * 44 + "_2.pdf"]
        self.assertEqual(safe_filename(title, taken, ".pdf"), "x" * 44 + "_3.pdf")

    def test_ac6_none_means_no_limit(self):
        self.assertEqual(
            safe_filename("word " * 500, [], ".pdf", max_length=None),
            "_".join(["word"] * 500) + ".pdf",
        )

    def test_ac6_caller_sets_a_longer_limit(self):
        title = "word " * 30
        name = safe_filename(title, [], max_length=100)
        self.assertEqual(name, "_".join(["word"] * 20))
        self.assertEqual(len(name), 99)

    def test_ac8_limit_that_is_not_an_int_is_rejected_naming_its_type(self):
        for value, type_name in [("50", "str"), (True, "bool"), (50.0, "float")]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(
                    TypeError, f"^max_length must be an int or None, not {type_name}$"
                ):
                    safe_filename("Report", [], max_length=value)

    def test_ac8_limit_below_one_plus_the_extension_is_rejected(self):
        for extension, value, minimum in [(".pdf", 4, 5), ("pdf", 4, 5), ("", 0, 1), ("", -1, 1)]:
            with self.subTest(extension=extension, max_length=value):
                with self.assertRaisesRegex(
                    ValueError, f"^max_length must be at least {minimum}$"
                ):
                    safe_filename("Report", [], extension=extension, max_length=value)

    def test_ac8_limit_of_one_plus_the_extension_works(self):
        self.assertEqual(safe_filename("Report", [], extension=".pdf", max_length=5), "R.pdf")
        self.assertEqual(safe_filename("Report", [], max_length=1), "R")

    def test_ac9_no_free_name_fits_within_the_limit(self):
        with self.assertRaisesRegex(
            ValueError, "no free file name fits within max_length"
        ):
            safe_filename("R", ["R.pdf"], ".pdf", max_length=5)

    def test_ac9_every_numbered_name_that_fits_is_taken(self):
        # max_length 7 with ".pdf": "R.pdf", "R_2.pdf" ... "R_9.pdf" fit; "_10"
        # leaves no room for the stem.
        taken = ["R.pdf"] + [f"R_{n}.pdf" for n in range(2, 10)]
        with self.assertRaisesRegex(
            ValueError, "no free file name fits within max_length"
        ):
            safe_filename("R", taken, ".pdf", max_length=7)
        self.assertEqual(safe_filename("R", taken[:-1], ".pdf", max_length=7), "R_9.pdf")
