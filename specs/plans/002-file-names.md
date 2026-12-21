# 002-file-names: turn a Title into a File name unique in its folder

## Goal
A Caller needs a safe name for a document's file in a folder, built from the document's Title the same way a Slug handles accents and symbols, but keeping the Title's case, using underscores, and never matching a file already in the folder.

## Context
- **Size:** full — new capability (File names), and it shares 001's rule for splitting a Title into Groups, so the component Title groups is created and 001 refers to it.
- **Capability spec:** `specs/002-file-names/spec.md` on this branch (the spec wins if it and this plan ever disagree). Also changed: `specs/001-slugs/spec.md`, which uses the component; its behaviour does not change.
- **Component specs:** `specs/components/title-groups.md` (new)
- **Glossary:** `specs/glossary.md`; use its names in code and tests (File name, Group, Title groups, Title, Slug, Caller)
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **Title groups G1 — A Title splits into its Groups** (added)
- **Title groups G2 — Composed and decomposed accents give the same Groups** (added)
- **002 AC1 — Title becomes a File name** (added)
- **002 AC2 — Title with no letters or digits is rejected** (added)
- **002 AC3 — A taken name gets the smallest free number** (added)
- **001 AC1 — Title becomes a Slug** (changed): it now refers to Title groups instead of stating the rule itself. The behaviour is the same, so the existing tests in `tests/test_slugify.py` stay as they are and must still pass; `slugify` changes to use `_title_groups`.
- **001 AC3 — Long Slug is shortened at a Group boundary** (changed): wording only ("Group" capitalised as the glossary term); no code or test change.

## Decisions
- **Title groups D1–D3** — any script kept; NFC, and accent marks stay with their letter; case kept
- **001 D1** — a Slug is built from the Title's Groups (it replaced "letters and digits from any script are kept", which moved to Title groups D1)
- **001 D4** — each Group is lowercased after it is split off (it replaced "accent marks stay with their letter", which moved to Title groups D2)
- **001 D5** — wording only ("Group" as the glossary term; the reference to D4 is gone); no code change
- **002 D1–D6** — Groups from Title groups; underscores, case kept; `ValueError`; match ignoring case and NFC form; `_2`, `_3` suffix; the Caller passes the names, without extensions

## Where to work

| AC | Test location | Code |
| --- | --- | --- |
| G1, G2 | `tests/test_title_groups.py` (new) | `textkit/__init__.py` `_title_groups` (new, private) |
| 001 AC1, AC3 | `tests/test_slugify.py` (unchanged) | `textkit/__init__.py` `slugify`: replace its own run-splitting loop with `_title_groups`, then lowercase each Group |
| 002 AC1–AC3 | `tests/test_file_name.py` (new) | `textkit/__init__.py` `file_name` (new, public) |

Follow `tests/test_slugify.py` for test style (`unittest`, test names start `test_<ac>_`, e.g. `test_g1_…`, `test_ac3_…`). `file_name` needs type hints (`Collection` from `collections.abc`) and a docstring (constitution). Export nothing new beyond `file_name`.

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (G1) Tests for `_title_groups`: plain words, runs of punctuation and spaces, digits, case kept, letters from other scripts, an accent mark not after a letter separates, no letters or digits gives `[]`; then write `_title_groups`
  - Red: (G1) 7 test_g1_* tests fail against a stub returning `[title]`: lists differ (Title not split)
  - Red: (G1) test_g1_accent_mark_stays_with_letter_without_composed_form passed at once — the stub returns the Title whole; fails with the accent-mark joining removed from `_title_groups`
  - Green: (G1) 8 test_g1_* tests
- [x] (G2) Test that a decomposed accent gives the same Groups as the composed one, in composed form
  - Red: (G2) test_g2_decomposed_accent_gives_same_groups_in_composed_form passed at once — G1's `_title_groups` already applies NFC; fails with the NFC step removed from `_title_groups`
  - Green: (G2) test_g2_decomposed_accent_gives_same_groups_in_composed_form
- [x] (001 AC1) Refactor `slugify` to use `_title_groups` and lowercase each Group; `tests/test_slugify.py` stays green unchanged (including the "İstanbul" test)
- [x] (002 AC1) Tests for `file_name` with no taken names: Groups joined by `_`, case and accents kept, no `_` at start or end; then write `file_name`
  - Red: (002 AC1) 6 test_ac1_* tests in tests/test_file_name.py fail: stub returns ""
  - Green: (002 AC1) 6 test_ac1_* tests
- [x] (002 AC2) Tests that empty, spaces-only, punctuation-only and accent-marks-only Titles raise `ValueError` whose message starts "No File name for this Title:"
  - Red: (002 AC2) 4 test_ac2_* tests fail: no ValueError raised
  - Green: (002 AC2) 4 test_ac2_* tests
- [x] (002 AC3) Tests: a taken name gets `_2`; with `_2` taken too it gets `_3`; a gap gives the smallest free number; matching ignores case and composed/decomposed form; `existing` given as a list or a set; `file_name` does not change a list it is given
  - Red: (002 AC3) 7 test_ac3_* tests fail: no suffix added (e.g. 'Hello_World' != 'Hello_World_2')
  - Red: (002 AC3) test_ac3_does_not_change_the_list_it_is_given passed at once — `file_name` never wrote to `existing`; fails with `file_name` breaking it by clearing `existing` before it returns
  - Green: (002 AC3) 8 test_ac3_* tests

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Finding #87 (001 AC3 can return an empty Slug when a letter has more than 50 accent marks): it needs its own `/spec 001` change.
- File extensions, a length limit and reserved names such as `CON` (002 Non-goals).
