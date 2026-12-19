import unittest
from textkit import safe_filename


class SafeFilenameTest(unittest.TestCase):
    def test_ac1_joins_groups_with_underscores_keeping_case_and_extension(self):
        self.assertEqual(
            safe_filename("Café Menu: 2026!", extension=".md"), "Cafe_Menu_2026.md"
        )

    def test_ac1_without_extension_has_no_dot(self):
        self.assertEqual(safe_filename("Hello, World!"), "Hello_World")

    def test_ac1_extension_used_exactly_as_given(self):
        self.assertEqual(safe_filename("notes", extension=".TXT"), "notes.TXT")

    def test_g1_keeps_letter_case_and_digits_in_order(self):
        self.assertEqual(
            safe_filename("  --Top 10 TIPS for 2024?!  "), "Top_10_TIPS_for_2024"
        )

    def test_g1_runs_of_other_characters_separate_groups(self):
        self.assertEqual(safe_filename("a   b,.;c__d--e - _f"), "a_b_c_d_e_f")

    def test_g2_folds_accented_letters_keeping_case(self):
        self.assertEqual(safe_filename("Ångström"), "Angstrom")

    def test_g2_leaves_out_characters_with_no_ascii_form(self):
        self.assertEqual(safe_filename("Straße"), "Strae")
        self.assertEqual(safe_filename("Tokyo 東京"), "Tokyo")

    def test_g3_drops_straight_apostrophe(self):
        self.assertEqual(safe_filename("Don't Panic"), "Dont_Panic")

    def test_g3_drops_curly_apostrophe(self):
        self.assertEqual(safe_filename("Don’t Panic"), "Dont_Panic")

    def assert_no_file_name(self, title, **kwargs):
        with self.assertRaises(ValueError) as caught:
            safe_filename(title, **kwargs)
        self.assertEqual(
            str(caught.exception),
            "Title has no ASCII letters or digits to make a file name from: "
            + repr(title),
        )

    def test_ac5_message_shows_title_as_in_spec_example(self):
        with self.assertRaises(ValueError) as caught:
            safe_filename("!!!")
        self.assertEqual(
            str(caught.exception),
            "Title has no ASCII letters or digits to make a file name from: '!!!'",
        )

    def test_ac5_empty_title_raises_value_error(self):
        self.assert_no_file_name("")

    def test_ac5_whitespace_and_apostrophes_only_title_raises_value_error(self):
        self.assert_no_file_name("  '’ ")

    def test_ac5_title_with_no_ascii_form_raises_value_error(self):
        self.assert_no_file_name("日本語")

    def test_ac5_raises_with_other_valid_arguments(self):
        self.assert_no_file_name("!!!", existing=["a.md"], extension=".md")
        self.assert_no_file_name("日本語", extension=".md", max_length=50)

    def assert_bad_extension(self, extension, title="Report"):
        with self.assertRaises(ValueError) as caught:
            safe_filename(title, extension=extension)
        self.assertEqual(
            str(caught.exception),
            "extension must be empty or like '.md': " + repr(extension),
        )

    def test_ac6_extension_without_dot_raises_value_error(self):
        self.assert_bad_extension("md")

    def test_ac6_lone_dot_raises_value_error(self):
        self.assert_bad_extension(".")

    def test_ac6_space_in_extension_raises_value_error(self):
        self.assert_bad_extension(".m d")

    def test_ac6_slash_in_extension_raises_value_error(self):
        self.assert_bad_extension("/.md")
        self.assert_bad_extension(".md/")

    def test_ac6_empty_part_raises_value_error(self):
        self.assert_bad_extension("..md")

    def test_ac6_extension_checked_before_title(self):
        self.assert_bad_extension("md", title="!!!")

    def test_ac6_accepts_several_parts(self):
        self.assertEqual(
            safe_filename("backup", extension=".tar.gz"), "backup.tar.gz"
        )

    def test_ac6_accepts_empty_extension(self):
        self.assertEqual(safe_filename("backup", extension=""), "backup")

    def test_ac2_taken_name_gets_2(self):
        self.assertEqual(
            safe_filename("Report", existing=["Report.md"], extension=".md"),
            "Report_2.md",
        )

    def test_ac2_takes_smallest_free_number(self):
        self.assertEqual(
            safe_filename(
                "Report", existing=["Report.md", "Report_2.md"], extension=".md"
            ),
            "Report_3.md",
        )

    def test_ac2_skips_only_taken_numbers(self):
        self.assertEqual(
            safe_filename(
                "Report", existing=["Report.md", "Report_3.md"], extension=".md"
            ),
            "Report_2.md",
        )

    def test_ac2_unrelated_and_duplicate_names_do_not_matter(self):
        existing = ["Other.md", "Report.txt", "Report", "Report.md", "Report.md"]
        self.assertEqual(
            safe_filename("Report", existing=existing, extension=".md"),
            "Report_2.md",
        )

    def test_ac2_free_name_with_existing_names_is_unchanged(self):
        self.assertEqual(
            safe_filename("Report", existing=["Other.md"], extension=".md"),
            "Report.md",
        )

    def test_ac2_d2_existing_names_as_list_set_or_generator(self):
        names = ["Report.md", "Report_2.md"]
        for existing in (list(names), set(names), (name for name in names)):
            self.assertEqual(
                safe_filename("Report", existing=existing, extension=".md"),
                "Report_3.md",
            )

    def test_ac2_title_ending_in_number_gets_its_own_number(self):
        self.assertEqual(
            safe_filename("Report 2", existing=["Report_2.md"], extension=".md"),
            "Report_2_2.md",
        )

    def test_ac3_lower_case_existing_name_counts_as_taken(self):
        self.assertEqual(
            safe_filename("Report", existing=["report.md"], extension=".md"),
            "Report_2.md",
        )

    def test_ac3_upper_case_existing_name_counts_as_taken(self):
        self.assertEqual(
            safe_filename("Report", existing=["REPORT.MD"], extension=".md"),
            "Report_2.md",
        )

    def test_ac3_numbered_name_clash_also_ignores_case(self):
        self.assertEqual(
            safe_filename(
                "Report", existing=["report.md", "REPORT_2.md"], extension=".md"
            ),
            "Report_3.md",
        )

    def test_ac4_con_counts_as_taken(self):
        self.assertEqual(safe_filename("Con"), "Con_2")

    def test_ac4_device_name_with_extension_counts_as_taken(self):
        self.assertEqual(safe_filename("nul", extension=".txt"), "nul_2.txt")

    def test_ac4_numbered_device_names_count_as_taken(self):
        self.assertEqual(safe_filename("COM1"), "COM1_2")
        self.assertEqual(safe_filename("lpt9", extension=".md"), "lpt9_2.md")

    def test_ac4_all_device_names_count_as_taken(self):
        names = ["CON", "PRN", "AUX", "NUL"]
        names += [f"COM{digit}" for digit in range(1, 10)]
        names += [f"LPT{digit}" for digit in range(1, 10)]
        for name in names:
            self.assertEqual(safe_filename(name.lower()), name.lower() + "_2")

    def test_ac4_names_that_only_start_like_device_names_are_free(self):
        self.assertEqual(safe_filename("Console"), "Console")
        self.assertEqual(safe_filename("COM10"), "COM10")
        self.assertEqual(safe_filename("COM0"), "COM0")

    def test_ac4_device_name_and_existing_name_both_skipped(self):
        self.assertEqual(
            safe_filename("Con", existing=["con_2.md"], extension=".md"), "Con_3.md"
        )

    def assert_bad_max_length(self, max_length, title="Report", extension=""):
        with self.assertRaises(ValueError) as caught:
            safe_filename(title, extension=extension, max_length=max_length)
        self.assertEqual(str(caught.exception), "max_length must be 1 or more")

    def test_ac8_max_length_0_raises_value_error(self):
        self.assert_bad_max_length(0)

    def test_ac8_negative_max_length_raises_value_error(self):
        self.assert_bad_max_length(-5)

    def test_ac8_max_length_checked_before_extension_and_title(self):
        self.assert_bad_max_length(0, title="!!!")
        self.assert_bad_max_length(0, extension="md")
        self.assert_bad_max_length(-5, title="!!!", extension="md")

    def test_ac7_g4_keeps_whole_groups_that_fit_with_extension(self):
        self.assertEqual(
            safe_filename("A Very Long Title", extension=".md", max_length=14),
            "A_Very_Long.md",
        )

    def test_ac7_ac2_stem_shrinks_to_make_room_for_number(self):
        self.assertEqual(
            safe_filename(
                "Report Card Summary",
                existing=["Report_Card_Summary.md"],
                extension=".md",
                max_length=22,
            ),
            "Report_Card_2.md",
        )

    def test_ac7_g4_name_under_max_length_is_unchanged(self):
        self.assertEqual(
            safe_filename("Hello World", extension=".md", max_length=40),
            "Hello_World.md",
        )

    def test_ac7_g4_name_exactly_at_max_length_is_unchanged(self):
        self.assertEqual(
            safe_filename("Hello World", extension=".md", max_length=14),
            "Hello_World.md",
        )

    def test_ac7_g4_cut_right_after_a_group_drops_only_the_underscore(self):
        self.assertEqual(
            safe_filename("Hello World", extension=".md", max_length=8), "Hello.md"
        )

    def test_ac7_g5_first_group_longer_than_room_is_cut(self):
        self.assertEqual(
            safe_filename("Supercalifragilistic day", extension=".md", max_length=8),
            "Super.md",
        )

    def test_ac7_g5_room_of_one_keeps_first_character(self):
        self.assertEqual(safe_filename("Hello World", max_length=1), "H")

    def test_ac7_g5_cut_group_keeps_case(self):
        self.assertEqual(safe_filename("ÅNGSTRÖM unit", max_length=3), "ANG")

    def test_ac7_ac2_cut_first_group_shrinks_for_number(self):
        self.assertEqual(
            safe_filename("Reports", existing=["Repo.md"], extension=".md", max_length=7),
            "Re_2.md",
        )

    def test_ac7_ac2_two_digit_number_shrinks_stem_again(self):
        existing = ["Abcde.md"] + [f"Abc_{n}.md" for n in range(2, 10)]
        self.assertEqual(
            safe_filename("Abcdef", existing=existing, extension=".md", max_length=8),
            "Ab_10.md",
        )

    def test_ac7_result_never_longer_than_max_length(self):
        title = "The Quick Brown Fox Jumps Over the Lazy Dog"
        existing = ["the_quick_brown.md", "The_Quick_2.md", "the.md"]
        for max_length in range(6, 60):
            result = safe_filename(
                title, existing=existing, extension=".md", max_length=max_length
            )
            self.assertLessEqual(len(result), max_length)
            self.assertNotIn(result.lower(), {name.lower() for name in existing})

    def assert_no_room(self, max_length, title="Report", **kwargs):
        with self.assertRaises(ValueError) as caught:
            safe_filename(title, max_length=max_length, **kwargs)
        self.assertEqual(
            str(caught.exception),
            "no free file name fits in max_length: " + str(max_length),
        )

    def test_ac9_extension_fills_max_length(self):
        self.assert_no_room(3, extension=".md")

    def test_ac9_message_as_in_spec(self):
        with self.assertRaises(ValueError) as caught:
            safe_filename("Report", extension=".md", max_length=3)
        self.assertEqual(
            str(caught.exception), "no free file name fits in max_length: 3"
        )

    def test_ac9_taken_name_leaves_no_room_for_number(self):
        self.assert_no_room(4, title="R", existing=["R.md"], extension=".md")

    def test_ac9_taken_names_without_extension_leave_no_room(self):
        self.assert_no_room(1, title="A", existing=["a"])

    def test_ac9_runs_out_of_room_as_numbers_grow(self):
        existing = ["A"] + [f"A_{n}" for n in range(2, 10)]
        self.assert_no_room(3, title="A", existing=existing)

    def test_ac9_last_name_that_fits_is_still_returned(self):
        existing = ["A"] + [f"A_{n}" for n in range(2, 9)]
        self.assertEqual(safe_filename("A", existing=existing, max_length=3), "A_9")
