import unittest
from textkit import safe_filename, slugify


class SafeFilenameTest(unittest.TestCase):
    def test_ac1_title_becomes_file_name(self):
        self.assertEqual(
            safe_filename("Crème Brûlée: Q3 Report", extension=".pdf"),
            "Creme_Brulee_Q3_Report.pdf",
        )

    def test_ac1_no_extension_by_default(self):
        self.assertEqual(safe_filename("Hello, World!"), "Hello_World")

    def test_ac1_empty_existing_names(self):
        self.assertEqual(safe_filename("Report", extension=".pdf", existing=[]), "Report.pdf")

    def test_ac2_same_ascii_parts_as_slug(self):
        titles = [
            "Crème Brûlée: Q3 Report",
            "Don't Panic",
            "a日b",
            "ﬁle x²",
            "  --MiXeD   Case--  ",
            "Привет, World 2024",
            "word " * 60,
        ]
        for title in titles:
            with self.subTest(title=title):
                file_name = safe_filename(title, max_length=None)
                self.assertEqual(
                    file_name.lower().replace("_", "-"), slugify(title, max_length=None)
                )

    def test_ac3_taken_name_gets_lowest_free_number(self):
        existing = ["Report.pdf", "Report_2.pdf", "Report_3.pdf"]
        self.assertEqual(
            safe_filename("Report", extension=".pdf", existing=existing), "Report_4.pdf"
        )

    def test_ac3_matching_ignores_case(self):
        existing = ["report.PDF", "REPORT_2.pdf"]
        self.assertEqual(
            safe_filename("Report", extension=".pdf", existing=existing), "Report_3.pdf"
        )

    def test_ac3_fills_a_gap(self):
        existing = ["Report.pdf", "Report_3.pdf"]
        self.assertEqual(
            safe_filename("Report", extension=".pdf", existing=existing), "Report_2.pdf"
        )

    def test_ac3_title_already_ending_in_number(self):
        self.assertEqual(
            safe_filename("Report 2", extension=".pdf", existing=["Report_2.pdf"]),
            "Report_2_2.pdf",
        )

    def test_ac3_existing_names_as_list_set_or_generator(self):
        names = ["Report.pdf", "Report_2.pdf"]
        for existing in [names, set(names), (name for name in names)]:
            with self.subTest(kind=type(existing).__name__):
                self.assertEqual(
                    safe_filename("Report", extension=".pdf", existing=existing),
                    "Report_3.pdf",
                )

    def test_ac4_reserved_names_count_as_taken(self):
        for title, expected in [
            ("con", "con_2.txt"),
            ("Nul", "Nul_2.txt"),
            ("com1", "com1_2.txt"),
            ("LPT9", "LPT9_2.txt"),
            ("PRN", "PRN_2.txt"),
            ("aux", "aux_2.txt"),
        ]:
            with self.subTest(title=title):
                self.assertEqual(safe_filename(title, extension=".txt"), expected)

    def test_ac4_reserved_without_extension(self):
        self.assertEqual(safe_filename("con"), "con_2")

    def test_ac4_names_that_only_start_like_reserved_are_free(self):
        for title in ["COM10", "CONSOLE", "LPT0", "con x"]:
            with self.subTest(title=title):
                self.assertNotRegex(safe_filename(title), r"_2$")

    def test_ac5_default_limit_is_100_for_whole_name(self):
        title = "word " * 50  # 50 ASCII parts of 4, joined: 249 characters
        file_name = safe_filename(title, extension=".pdf")
        # 19 parts give 94 characters; 94 + 4 = 98 <= 100, 20 parts would give 103.
        self.assertEqual(file_name, "_".join(["word"] * 19) + ".pdf")

    def test_ac5_passed_max_length(self):
        self.assertEqual(
            safe_filename("Quarterly Sales Report", extension=".pdf", max_length=20),
            "Quarterly_Sales.pdf",
        )

    def test_ac5_suffix_and_extension_kept_whole(self):
        file_name = safe_filename(
            "Quarterly Sales Report",
            extension=".pdf",
            existing=["Quarterly_Sales.pdf"],
            max_length=20,
        )
        self.assertEqual(file_name, "Quarterly_2.pdf")

    def test_ac5_first_part_longer_than_room_is_cut(self):
        self.assertEqual(
            safe_filename("Supercalifragilistic", extension=".txt", max_length=10),
            "Superc.txt",
        )

    def test_ac5_cut_stem_that_becomes_taken_moves_on(self):
        # The whole stem "Annual_Report" fits, but with "_2" the stem is cut to
        # "Annual", and "Annual_2.pdf" is taken, so the next number is tried.
        file_name = safe_filename(
            "Annual Report",
            extension=".pdf",
            existing=["Annual_Report.pdf", "Annual_2.pdf"],
            max_length=17,
        )
        self.assertEqual(file_name, "Annual_3.pdf")

    def test_ac5_result_never_longer_than_limit(self):
        existing = [f"Ab_Cd_{n}.x" for n in range(2, 30)] + ["Ab_Cd.x"]
        for limit in range(8, 20):
            with self.subTest(limit=limit):
                file_name = safe_filename(
                    "Ab Cd Ef Gh", extension=".x", existing=existing, max_length=limit
                )
                self.assertLessEqual(len(file_name), limit)

    def test_ac6_none_means_no_limit(self):
        self.assertEqual(
            safe_filename("word " * 500, extension=".txt", max_length=None),
            "_".join(["word"] * 500) + ".txt",
        )

    def test_ac7_wrong_type_max_length_raises_type_error(self):
        for value, name in [("10", "str"), (1.5, "float"), (True, "bool"), (False, "bool")]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError) as caught:
                    safe_filename("Report", max_length=value)
                self.assertIn(name, str(caught.exception))

    def test_ac7_max_length_below_one_raises_value_error(self):
        for value in [0, -1]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "max_length must be at least 1"):
                    safe_filename("Report", max_length=value)

    def test_ac8_no_room_for_any_file_name(self):
        with self.assertRaisesRegex(ValueError, "no free file name fits within max_length"):
            safe_filename("Report", extension=".pdf", max_length=4)

    def test_ac8_no_room_for_a_free_file_name(self):
        # "R.pdf" fits but is taken; "R_2.pdf" would need 7 characters.
        with self.assertRaisesRegex(ValueError, "no free file name fits within max_length"):
            safe_filename("Report", extension=".pdf", existing=["R.pdf"], max_length=5)

    def test_ac8_one_character_of_room_is_enough(self):
        self.assertEqual(safe_filename("Report", extension=".pdf", max_length=5), "R.pdf")

    def test_ac9_title_with_no_ascii_part_is_rejected(self):
        for title in ["", "   ", "!!!", "日本語"]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError) as caught:
                    safe_filename(title, extension=".pdf")
                message = str(caught.exception)
                self.assertIn(repr(title), message)
                self.assertIn("no letters or digits that can make a file name", message)

    def assert_type_error_names(self, call, argument, type_name):
        with self.assertRaises(TypeError) as caught:
            call()
        message = str(caught.exception)
        self.assertIn(argument, message)
        self.assertIn(type_name, message)

    def test_ac10_title_of_wrong_type_is_rejected(self):
        for value, type_name in [(None, "NoneType"), (b"x", "bytes")]:
            with self.subTest(value=value):
                self.assert_type_error_names(
                    lambda: safe_filename(value), "title", type_name
                )

    def test_ac10_extension_of_wrong_type_is_rejected(self):
        self.assert_type_error_names(
            lambda: safe_filename("Report", extension=None), "extension", "NoneType"
        )

    def test_ac10_str_or_bytes_as_existing_names_is_rejected(self):
        for value, type_name in [("a.pdf", "str"), (b"a", "bytes")]:
            with self.subTest(value=value):
                self.assert_type_error_names(
                    lambda: safe_filename("Report", existing=value), "existing", type_name
                )

    def test_ac10_existing_names_that_cannot_be_iterated_are_rejected(self):
        self.assert_type_error_names(
            lambda: safe_filename("Report", existing=5), "existing", "int"
        )

    def test_ac10_existing_names_holding_non_str_are_rejected(self):
        self.assert_type_error_names(
            lambda: safe_filename("Report", existing=["a", 1]), "existing", "int"
        )

    def test_ac11_malformed_extension_is_rejected(self):
        for value in ["pdf", ".", ".p f", ".p/f", ".."]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as caught:
                    safe_filename("Report", extension=value)
                self.assertIn(repr(value), str(caught.exception))

    def test_ac11_well_formed_extension_is_kept_as_given(self):
        for value in [".pdf", ".tar.gz", ".PDF"]:
            with self.subTest(value=value):
                self.assertEqual(safe_filename("Report", extension=value), "Report" + value)
