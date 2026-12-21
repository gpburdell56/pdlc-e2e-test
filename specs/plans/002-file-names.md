# 002-file-names: File names from a Title

## Goal
A **Caller** can turn a **Title** into a **File name** that treats accents and symbols as a **Slug** does, keeps the **Title**'s letter case, joins groups with underscores and differs from every **Existing name** in the folder. The rule for groups and the cut moves into the **Title groups** component, so both capabilities share it.

## Context
- **Size:** full — new capability, with a new shared component and new glossary entries
- **Capability spec:** `specs/002-file-names/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** `specs/components/title-groups.md` (new). Affected capability: `specs/001-slugs/spec.md`, whose AC1, AC2, AC4 and AC5 point at the component's guarantees, and whose D4, D5, D6, D7 and D8 moved into the component as its D2–D6
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **G1 — Groups of letters and digits** (added, component)
- **G2 — Groups that fit are kept whole** (added, component)
- **G3 — A first group longer than 50 characters is cut inside it** (added, component)
- **001 AC1 — Slug from a Title** (changed): its rule for groups and joining points at G1 and G2; the behaviour is the same, so `tests/test_slugify.py` keeps its AC1 tests unchanged
- **001 AC2 — Letters outside ASCII are kept** (changed): marks and NFC point at G1; AC2 tests stay unchanged
- **001 AC4 — A long Slug is cut at a hyphen** (changed): the cut points at G2; AC4 tests stay unchanged
- **001 AC5 — A first group longer than 50 characters is cut inside it** (changed): the cut points at G3; AC5 tests stay unchanged
- **002 AC1 — File name from a Title** (added)
- **002 AC2 — A long File name is cut as a Slug is** (added)
- **002 AC3 — A Title with no letters or digits is rejected** (added)
- **002 AC4 — The extension goes at the end** (added)
- **002 AC5 — A File name differs from every Existing name** (added)

## Decisions
- **Title groups D1 — letter case stays with each capability**
- **Title groups D2 — separator is a parameter, the limit is fixed at 50 characters as `len` counts them** (moved from 001 D6)
- **Title groups D3 — marks stay with the letter before them** (moved from 001 D4)
- **Title groups D4 — normalise to NFC** (moved from 001 D5)
- **Title groups D5 — cut between groups when the first fits** (moved from 001 D7)
- **Title groups D6 — cut inside a first group longer than 50** (moved from 001 D8)
- **002 D1 — the Caller passes the Existing names** (pure function)
- **002 D2 — keep letter case, join with underscores**
- **002 D3 — same groups and 50-character cut as a Slug**
- **002 D4 — match ignoring letter case and accent encoding**
- **002 D5 — `_2`, `_3`… before the extension**
- **002 D6 — the number goes after the cut**
- **002 D7 — raise `ValueError` for no letters or digits**

## Where to work
- `textkit/__init__.py`: extract `_title_groups` and `_join_within` from `slugify`, rename `_MAX_SLUG_LENGTH` to `_MAX_LENGTH`, make `slugify` call them, and add `file_name` next to `slugify`. Follow `slugify`'s docstring style.
- `tests/test_slugify.py` shows the test style: one `unittest.TestCase`, test names starting with the id (`test_ac1_…`, `test_g1_…`).

| AC | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_title_groups.py` | `textkit/__init__.py` `_title_groups` |
| G2 | `tests/test_title_groups.py` | `textkit/__init__.py` `_join_within` |
| G3 | `tests/test_title_groups.py` | `textkit/__init__.py` `_join_within` |
| 001 AC1, AC2, AC4, AC5 | `tests/test_slugify.py` (unchanged) | `textkit/__init__.py` `slugify` |
| 002 AC1 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| 002 AC2 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| 002 AC3 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| 002 AC4 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| 002 AC5 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (G1) Add `_title_groups` with tests in `tests/test_title_groups.py`: NFC, marks staying with the letter before them, a mark with no letter before it, scripts without case, letter case kept, empty list for no letters or digits
  - Red: (G1) 6 test_g1_* tests fail: stub `_title_groups` returns []
  - Green: (G1) 6 test_g1_* tests
  - Red: (G1) test_g1_empty_list_for_no_letters_or_digits passed at once — the G1 walk gives no groups for these; fails with `return groups` changed to `return groups or [text]`
- [x] (G2, G3) Add `_join_within` with tests: exactly 50, 51 dropping the last group, no separator at the end, a group with marks kept or dropped whole, first group longer than 50 cut without parting marks, a letter with more than 49 marks
  - Red: (G2, G3) 9 test_g2_*/test_g3_* tests fail: stub `_join_within` returns ""
  - Green: (G2, G3) 9 test_g2_*/test_g3_* tests
- [x] (G1, G2, G3, 001 AC1, AC2, AC4, AC5) Make `slugify` use `_title_groups` and `_join_within`; `tests/test_slugify.py` stays green, unchanged
- [x] (AC1) Add `file_name` with tests in `tests/test_file_name.py`: case kept, runs of other characters become one underscore, none at the ends, accents kept
  - Red: (AC1) 5 test_ac1_* tests fail: stub `file_name` returns the Title unchanged
  - Green: (AC1) 5 test_ac1_* tests
  - Red: (AC1) test_ac1_letter_case_is_kept passed at once — the stub returned the Title unchanged and the AC1 code keeps case; fails with `title` lower-cased before `_title_groups`
- [x] (AC2) Test the cut at 50 characters with underscores
  - Red: (AC2) test_ac2_51_characters_drops_the_last_group and test_ac2_first_group_longer_than_50_is_cut_inside_it passed at once — AC1's call to `_join_within` cuts; fail with it replaced by `"_".join(...)`
  - Red: (AC2) test_ac2_exactly_50_characters_with_underscores_is_kept passed at once — `_join_within` keeps exactly 50; fails with its `> _MAX_LENGTH` changed to `>= _MAX_LENGTH`
- [x] (AC3) Test `ValueError` whose message starts with `No File name for this Title:`, for an empty **Title** and ones of only spaces, punctuation or combining marks
  - Red: (AC3) test_ac3_rejects_title_with_no_letters_or_digits fails: IndexError raised, no ValueError, for all 4 Titles
  - Green: (AC3) test_ac3_rejects_title_with_no_letters_or_digits
- [x] (AC4) Test that the extension is added as given
  - Red: (AC4) 3 test_ac4_* tests fail: no extension at the end
  - Green: (AC4) 3 test_ac4_* tests
- [x] (AC5) Test `_2`, then `_3` when `_2` is taken too, a match that differs only in letter case, one where accents are written as a base letter plus a mark, the number placed before the extension, and a 50-character base keeping its full length with the number after it
  - Red: (AC5) 6 test_ac5_* tests fail: Existing names ignored, no `_2`/`_3` added
  - Green: (AC5) 6 test_ac5_* tests
  - Red: (AC5) test_ac5_existing_name_with_other_extension_does_not_match passed at once — Existing names were ignored before AC5's code; fails with each Existing name's extension replaced by the Caller's before matching
- [x] Export `file_name` from `textkit` and give it a docstring that says what it returns

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function has a docstring that says what it returns

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Any change to how `slugify` behaves: 001's criteria point at the component but ask for the same results
- Reading folders or checking the extension (002 Non-goals)
- Names reserved on Windows, such as `CON`
