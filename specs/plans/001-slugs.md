# 001-slugs: turn a Title into a Slug

## Goal
A **Caller** needs to turn a **Title** into a **Slug** for a URL with one call, and to get an error instead of an empty **Slug** when the **Title** has no letters or digits.

## Context
- **Size:** full — new capability
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests (**Caller**, **Title**, **Slug**)
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-slugs.md` finds it, and `git show <hash> -- specs/` shows what changed
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Slug from a Title** (added)
- **AC2 — Letters outside ASCII are kept** (added)
- **AC3 — A Title with no letters or digits is rejected** (added)

## Decisions
- **D1 — One hyphen between groups, none at the ends**
- **D2 — Keep letters and digits from every script**
- **D3 — Raise `ValueError` for a Title with no letters or digits**
- **D4 — Combining marks stay with the letter or digit before them**
- **D5 — Normalise the Title to NFC**

## Where to work
Add `slugify` to `textkit/__init__.py`, next to `word_count`, following the spec's Implementation section. Add a new test module following the style of `tests/test_word_count.py` (`unittest`, imports from `textkit`).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC1) Add `slugify(title: str) -> str` with type hints and a docstring that says what it returns; tests cover lower case, runs of spaces and punctuation collapsing to one hyphen, no hyphen at the start or end, and digits kept.
  - Red: (AC1) 5 test_ac1_* tests fail: stub returns the Title unchanged
  - Green: (AC1) 5 test_ac1_* tests
- [x] (AC2) Tests for letters outside ASCII: an accented Latin letter written as one character and as base letter plus combining accent (same **Slug**), a Devanagari **Title** such as `हिंदी` whose vowel signs stay in one group, `İstanbul` (the mark from lower case stays with its letter), and a script without case such as `日本`.
  - Red: (AC2) 3 tests fail: test_ac2_base_letter_plus_combining_accent_gives_same_slug, test_ac2_devanagari_vowel_signs_stay_in_one_group, test_ac2_mark_from_lower_case_stays_with_its_letter — combining marks split groups or are dropped, no NFC
  - Red: (AC2) test_ac2_accented_letter_as_one_character_is_kept and test_ac2_script_without_case_is_kept passed at once — AC1's isalnum grouping covers them; fail with the check limited to ASCII
  - Green: (AC2) 5 test_ac2_* tests
- [x] (AC3) Tests that `slugify` raises `ValueError` for an empty **Title**, one of only spaces, one of only punctuation, and one of only combining marks.
  - Red: (AC3) 4 test_ac3_* tests fail: no ValueError raised
  - Green: (AC3) 4 test_ac3_* tests
- [x] (AC2) (added) Remove the NFC pass before lower case, which no test needs (acceptance review round 1), and update the Implementation section to match.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] `slugify` has a docstring that says what it returns (constitution: Definition of done: additions)

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A length limit, unique **Slug**s, ASCII spelling of other scripts and other separators (the spec's Non-goals).
- Any change to `word_count`.
