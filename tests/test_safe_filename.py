import unittest
from textkit import safe_filename


class SafeFilenameTest(unittest.TestCase):
    def test_ac1_title_becomes_file_name(self):
        self.assertEqual(safe_filename("Crème Brûlée!"), "Creme_Brulee")

    def test_ac1_keeps_letter_case_and_digits(self):
        self.assertEqual(safe_filename("Report 2"), "Report_2")
        self.assertEqual(safe_filename("MiXeD case"), "MiXeD_case")

    def test_ac1_runs_of_separators_become_one_underscore(self):
        self.assertEqual(safe_filename("  Don't -- Panic!  "), "Don_t_Panic")

    def test_ac10_title_that_is_not_a_str_is_rejected(self):
        for value, type_name in [(None, "NoneType"), (b"abc", "bytes"), (42, "int")]:
            with self.subTest(title=value):
                with self.assertRaisesRegex(TypeError, f"title .*{type_name}"):
                    safe_filename(value)

    def test_ac10_extension_that_is_not_a_str_is_rejected(self):
        for value, type_name in [(None, "NoneType"), (b".pdf", "bytes"), (1, "int")]:
            with self.subTest(extension=value):
                with self.assertRaisesRegex(TypeError, f"extension .*{type_name}"):
                    safe_filename("Report", extension=value)

    def test_ac10_taken_that_is_a_str_or_bytes_is_rejected(self):
        for value, type_name in [("Report.pdf", "str"), (b"Report.pdf", "bytes")]:
            with self.subTest(taken=value):
                with self.assertRaisesRegex(TypeError, f"taken .*{type_name}"):
                    safe_filename("Report", taken=value)

    def test_ac10_taken_that_is_not_iterable_is_rejected(self):
        for value, type_name in [(None, "NoneType"), (3, "int")]:
            with self.subTest(taken=value):
                with self.assertRaisesRegex(TypeError, f"taken .*{type_name}"):
                    safe_filename("Report", taken=value)

    def test_ac10_taken_name_that_is_not_a_str_is_rejected(self):
        for value, type_name in [(["a.pdf", None], "NoneType"), ([b"a.pdf"], "bytes"), ((n for n in [7]), "int")]:
            with self.subTest(taken=value):
                with self.assertRaisesRegex(TypeError, f"taken .*{type_name}"):
                    safe_filename("Report", taken=value)

    def test_ac9_title_with_no_title_parts_is_rejected_showing_its_repr(self):
        for title in ["", "   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                with self.assertRaisesRegex(
                    ValueError, "has no letters or digits that can make a file name"
                ) as cm:
                    safe_filename(title)
                self.assertIn(repr(title), str(cm.exception))

    def test_ac9_message_shows_the_title_as_given(self):
        # NFKD turns "…" into "...": the message must show the Title as passed.
        with self.assertRaises(ValueError) as cm:
            safe_filename("…")
        self.assertIn(repr("…"), str(cm.exception))
        self.assertNotIn(repr("..."), str(cm.exception))

    def test_ac8_limit_below_one_is_rejected(self):
        for value in [0, -1]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(ValueError, "^max_length must be at least 1$"):
                    safe_filename("Report", max_length=value)

    def test_ac8_limit_that_is_not_an_int_is_rejected_naming_its_type(self):
        for value, type_name in [("50", "str"), (50.0, "float"), (True, "bool")]:
            with self.subTest(max_length=value):
                with self.assertRaisesRegex(
                    TypeError, f"^max_length must be an int or None, not {type_name}$"
                ):
                    safe_filename("Report", max_length=value)

    def test_ac2_extension_is_added_as_given(self):
        for extension, expected in [(".pdf", "Report.pdf"), (".PDF", "Report.PDF"), (".tar.gz", "Report.tar.gz")]:
            with self.subTest(extension=extension):
                self.assertEqual(safe_filename("Report", extension=extension), expected)

    def test_ac2_empty_extension_adds_nothing(self):
        self.assertEqual(safe_filename("Report", extension=""), "Report")

    def test_ac3_extension_that_is_not_an_extension_is_rejected(self):
        for extension in ["pdf", ".", ".p df", "/x", ".pdf.", "..pdf", ".pdf/x", ".pdé"]:
            with self.subTest(extension=extension):
                with self.assertRaisesRegex(
                    ValueError, "extension must be empty or a '.' followed by letters and digits"
                ) as cm:
                    safe_filename("Report", extension=extension)
                self.assertIn(repr(extension), str(cm.exception))

    def test_ac4_taken_name_gets_the_first_free_number(self):
        self.assertEqual(
            safe_filename("Report", taken=["Report.pdf", "report_2.PDF"], extension=".pdf"),
            "Report_3.pdf",
        )

    def test_ac4_free_name_comes_back_unnumbered(self):
        self.assertEqual(
            safe_filename("Report", taken=["Notes.pdf", "Report_2.pdf"], extension=".pdf"),
            "Report.pdf",
        )

    def test_ac4_letter_case_is_ignored(self):
        self.assertEqual(
            safe_filename("Report", taken=["report.PDF"], extension=".pdf"), "Report_2.pdf"
        )
        self.assertEqual(safe_filename("Straße", taken=["STRA_E"]), "Stra_e_2")

    def test_ac4_taken_names_are_compared_with_casefold(self):
        # "Straße".casefold() is "strasse"; "Straße".lower() is not.
        self.assertEqual(safe_filename("Strasse", taken=["Straße"]), "Strasse_2")

    def test_ac4_extension_is_part_of_the_comparison(self):
        self.assertEqual(
            safe_filename("Report", taken=["Report.txt", "Report"], extension=".pdf"),
            "Report.pdf",
        )
        self.assertEqual(safe_filename("Report", taken=["Report.pdf"]), "Report")

    def test_ac4_taken_names_may_be_a_generator(self):
        names = (name for name in ["Report.pdf", "Report_2.pdf"])
        self.assertEqual(safe_filename("Report", taken=names, extension=".pdf"), "Report_3.pdf")

    def test_ac4_title_already_ending_in_a_number(self):
        self.assertEqual(safe_filename("Report 2", taken=["Report_2"]), "Report_2_2")

    def test_ac5_reserved_device_name_counts_as_taken(self):
        for title, expected in [("CON", "CON_2"), ("nul", "nul_2"), ("Com1", "Com1_2"), ("lpt9", "lpt9_2"), ("Prn", "Prn_2"), ("aux", "aux_2")]:
            with self.subTest(title=title):
                self.assertEqual(safe_filename(title), expected)

    def test_ac5_reserved_device_name_with_an_extension(self):
        self.assertEqual(safe_filename("nul", extension=".txt"), "nul_2.txt")
        self.assertEqual(safe_filename("CON", extension=".tar.gz"), "CON_2.tar.gz")

    def test_ac5_reserved_and_taken_together(self):
        self.assertEqual(safe_filename("aux", taken=["AUX_2.log"], extension=".log"), "aux_3.log")

    def test_ac5_names_that_only_look_reserved_are_free(self):
        for title in ["CONSOLE", "COM10", "LPT0", "COM", "NUL 1"]:
            with self.subTest(title=title):
                self.assertEqual(safe_filename(title), title.replace(" ", "_"))

    def test_ac6_long_file_name_is_cut_within_the_default_50(self):
        self.assertEqual(safe_filename("Word " * 20), "_".join(["Word"] * 10))

    def test_ac6_cut_keeps_room_for_the_extension(self):
        name = safe_filename("Word " * 20, extension=".pdf")
        self.assertEqual(name, "_".join(["Word"] * 9) + ".pdf")
        self.assertLessEqual(len(name), 50)

    def test_ac6_each_numbered_name_is_cut_again(self):
        title = "a" * 46 + " bc"  # File name "a"*46 + "_bc" is 49 characters
        first = "a" * 46 + "_bc.p"
        self.assertEqual(len(first), 51)
        self.assertEqual(
            safe_filename(title, extension=".p", max_length=51), first
        )
        self.assertEqual(
            safe_filename(title, taken=[first], extension=".p", max_length=51),
            "a" * 46 + "_2.p",
        )
        self.assertEqual(
            safe_filename("x" * 60, taken=["x" * 50, "x" * 48 + "_2"]),
            "x" * 48 + "_3",
        )

    def test_ac6_caller_sets_the_limit(self):
        name = safe_filename("The Quick Brown Fox Jumps", extension=".md", max_length=20)
        self.assertEqual(name, "The_Quick_Brown.md")

    def test_ac6_first_title_part_longer_than_room_is_cut(self):
        self.assertEqual(safe_filename("x" * 60, extension=".txt"), "x" * 46 + ".txt")

    def test_ac6_file_name_of_exactly_the_limit_comes_back_whole(self):
        self.assertEqual(safe_filename("a" * 46, extension=".pdf"), "a" * 46 + ".pdf")

    def test_ac6_none_means_no_limit(self):
        self.assertEqual(
            safe_filename("Word " * 100, extension=".pdf", max_length=None),
            "_".join(["Word"] * 100) + ".pdf",
        )

    def test_ac7_limit_with_no_room_for_the_extension_is_rejected(self):
        for limit in [4, 3, 1]:
            with self.subTest(max_length=limit):
                with self.assertRaisesRegex(
                    ValueError, "max_length is too small for the extension and number"
                ):
                    safe_filename("Report", extension=".pdf", max_length=limit)

    def test_ac7_limit_with_room_for_one_character_works(self):
        self.assertEqual(safe_filename("Report", extension=".pdf", max_length=5), "R.pdf")

    def test_ac7_limit_with_no_room_once_the_number_grows_is_rejected(self):
        # max_length 3: "Rep", then "R_2" ... "R_9" are taken; "R_10" can't fit.
        taken = ["Rep"] + [f"R_{n}" for n in range(2, 10)]
        with self.assertRaisesRegex(
            ValueError, "max_length is too small for the extension and number"
        ):
            safe_filename("Report", taken=taken, max_length=3)
        self.assertEqual(safe_filename("Report", taken=taken[:-1], max_length=3), "R_9")
