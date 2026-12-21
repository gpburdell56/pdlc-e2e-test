# 001-length-cap: cap a Slug at 50 characters, cutting at a hyphen where it can

## Goal
A **Caller** who turns a long **Title** into a **Slug** gets one of at most 50 characters that ends with whole groups of letters and digits when its first group fits, so it fits in a URL and still reads well.

## Context
- **Size:** full — adds criteria AC4 and AC5 and decisions D6–D8, narrows AC1, drops the non-goal on length, and changes the glossary's **Slug** entry
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests. This change adds "cut to at most 50 characters" to the **Slug** entry (Assumed (headless): approved).
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-length-cap.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** #100 001-slugs: word_count docstring does not say what it returns (the constitution's Definition of done addition covers every public function, so this change can't be done without it)

## Acceptance criteria
- **AC1 — Slug from a Title** (changed): its Given covers only a **Slug** of at most 50 characters. The existing AC1 tests use short **Title**s and stay as they are.
- **AC4 — A long Slug is cut at a hyphen** (added)
- **AC5 — A first group longer than 50 characters is cut inside it** (added)

## Decisions
- **D6 — A fixed limit of 50 characters, counted as Python counts a string**
- **D7 — Cut between groups of letters and digits when the first group fits**
- **D8 — Cut inside a first group longer than 50 characters**
- The non-goal "Limiting the length of a **Slug**" is gone; the non-goal "Letting the **Caller** choose a length limit other than 50 characters" takes its place.

## Where to work

| AC | Test location | Code |
| --- | --- | --- |
| AC4 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| #100 | none (docstring only) | `textkit/__init__.py` `word_count` |

`slugify` already builds a `groups` list and joins it; the cap goes after the `ValueError` check and before the join. Follow the test naming in `tests/test_slugify.py` (`test_acN_<what>`), one `SlugifyTest` class.

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC4) Cut a long **Slug** after the last whole group that fits in 50 characters. Tests: a **Slug** of exactly 50 characters is kept whole; one of 51 drops its last group; no hyphen at the end; a group of letters with combining marks is kept whole or dropped whole.
  - Red: (AC4) 3 test_ac4_* tests (51 characters, hyphen at the cut, group with marks dropped) fail: the whole Slug is returned uncut
  - Green: (AC4) 3 test_ac4_* tests
  - Red: (AC4) test_ac4_slug_of_exactly_50_characters_is_kept_whole and test_ac4_group_with_combining_marks_is_kept_whole passed at once — the cut's limit check covers them; fail with `>` changed to `>=`
  - Green: (AC4) test_ac4_slug_of_exactly_50_characters_is_kept_whole, test_ac4_group_with_combining_marks_is_kept_whole
- [x] (AC5) Cut a first group longer than 50 characters inside it. Tests: 60 ASCII letters give the first 50; a Devanagari group whose 51st character is a vowel sign ends before the letter the sign belongs to; one letter followed by more than 49 combining marks gives the first 50 characters.
  - Red: (AC5) 3 test_ac5_* tests fail: the first group is returned whole, longer than 50 characters
  - Green: (AC5) 3 test_ac5_* tests
- [x] (AC1, AC4, AC5) Update the docstring of `slugify` to say the **Slug** is at most 50 characters.
- [ ] (#100) Make the docstring of `word_count` say what it returns (the number of whitespace-separated **Word**s). Docstring only; no behaviour changes and no test is needed.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function has a docstring that says what it returns

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A length limit the **Caller** chooses (non-goal).
