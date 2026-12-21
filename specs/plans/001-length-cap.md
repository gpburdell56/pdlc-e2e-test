# 001-length-cap: cap Slugs at 50 characters without cutting a group

<!-- specs/plans/001-length-cap.md, on branch spec/001-length-cap. This plan hands the work from /spec to
     /build; the spec on the same branch says what the behaviour is. /build ticks the boxes as it goes
     and deletes this file in its last commit. -->

## Goal
Callers put Slugs in URLs, and a very long Title currently gives a very long Slug. `slugify` will return a Slug of at most 50 characters that ends at the end of a group, so it stays short and readable.

## Context
- **Size:** full — adds a criterion for a length limit and needs a new decision on what happens when the first group alone is longer than 50 characters; it also removes a Non-goal and adds the 50-character limit to the glossary's Slug entry
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests. This change adds the 50-character limit to the **Slug** entry.
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-length-cap.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Title becomes a Slug** (changed): its Then now defers to AC3 for Slugs over 50 characters. Existing AC1 tests use short Titles and stay as they are; no code change beyond AC3's.
- **AC3 — Long Slug is shortened at a group boundary** (added)

## Decisions
- **D4 — Accent marks stay with their letter** (relied on: a cut inside the first group never separates a letter or digit from its marks)
- **D5 — A Slug is at most 50 characters, cut only between groups** (added)

## Where to work
`slugify` in `textkit/__init__.py` already builds the list `runs`; change only the final join, as the spec's Implementation section describes. Extend `tests/test_slugify.py`, following its existing AC1/AC2 test style (`unittest`, test names prefixed with the AC id).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC3) Keep leading whole groups: a Title whose joined groups exceed 50 characters gives the longest leading run of whole groups within 50, with no trailing hyphen. Test the boundaries: exactly 50 characters is kept whole; 51 drops the last group.
  - Red: (AC3) test_ac3_slug_of_51_characters_drops_last_group and test_ac3_keeps_most_leading_whole_groups_without_trailing_hyphen fail: the whole joined Slug comes back, longer than 50 characters
  - Red: (AC3) test_ac3_slug_of_exactly_50_characters_is_kept_whole passed at once — no limit existed yet; fails with the join cut to 49 characters
  - Green: (AC3) test_ac3_slug_of_51_characters_drops_last_group, test_ac3_keeps_most_leading_whole_groups_without_trailing_hyphen, test_ac3_slug_of_exactly_50_characters_is_kept_whole
- [x] (AC3) Over-long first group: a first group longer than 50 characters is cut to its first 50 characters; when the 51st character is a combining mark, the cut moves back so that no letter or digit loses its marks (e.g. decomposed accented letters at the boundary).
  - Red: (AC3) 4 test_ac3_over_long_first_group_* and test_ac3_cut_* tests fail: the first group longer than 50 characters comes back whole
  - Green: (AC3) test_ac3_over_long_first_group_is_cut_to_50_characters, test_ac3_cut_keeps_letter_whose_marks_fit
  - Red: (AC3) test_ac3_cut_does_not_separate_letter_from_its_mark and test_ac3_cut_does_not_separate_letter_from_several_marks still fail with a plain cut at 50: the last letter loses its marks
  - Green: (AC3) test_ac3_cut_does_not_separate_letter_from_its_mark, test_ac3_cut_does_not_separate_letter_from_several_marks
- [x] (AC3) (added) A first group of exactly 50 characters is kept whole (from the acceptance review).
  - Red: (AC3) test_ac3_first_group_of_exactly_50_characters_is_kept_whole passed at once — the over-long check from task 2 covers it; fails with that check changed from > to >=
  - Green: (AC3) test_ac3_first_group_of_exactly_50_characters_is_kept_whole
- [x] (AC3) (added) A shorter group after a dropped group is not kept: only leading groups, in order (acceptance review round 2 BLOCKER).
  - Red: (AC3) test_ac3_shorter_group_after_dropped_group_is_not_kept passed at once — task 1's break out of the loop covers it; fails with break changed to continue
  - Green: (AC3) test_ac3_shorter_group_after_dropped_group_is_not_kept
- [x] (AC1) Check that the existing AC1 and AC2 tests still pass unchanged, and update the `slugify` docstring to mention the 50-character limit.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A length limit the Caller can choose (a Non-goal in the spec).
- Any change to which characters are kept or how groups are formed (AC1, D1–D4).
