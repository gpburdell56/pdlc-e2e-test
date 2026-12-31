# 001-length-limit: a Slug has at most 50 characters, all whole Words

## Goal
A Caller gets a Slug that is never longer than 50 characters and never ends in half a Word. The request gave no further reason for the limit.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-length-limit.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Letters and digits are kept in lower case** (changed): it holds only up to where AC6 ends the Slug. Its tests use short Titles and stay as they are.
- **AC2 — Everything else becomes single hyphens** (changed): it covers only the letters and digits the Slug keeps. Its tests stay as they are; a shortened Slug must not end with a hyphen either.
- **AC6 — A Slug has at most 50 characters and never part of a Word** (added)
- **AC7 — A Title whose first Word is too long is refused** (added)

## Decisions
- **D7 — Every Unicode combining mark that follows a letter belongs to that letter** (unchanged, but easy to break here)
- **D8 — The limit is always 50**
- **D9 — A long Slug ends only between two Words of the Title**
- **D10 — A first Word that is too long is refused**
- **D11 — The limit counts Unicode characters**
- **D12 — A Slug ends at the first Word that doesn't fit**

The change also replaces the Non-goal that said a Slug's length isn't limited.

## Where to work
All the code is in `slugify` in `textkit/__init__.py`; its signature stays the same. Today it turns every character that isn't kept into a space, then joins the parts with hyphens, so it loses where the Title's Words end.

- Keep the first two steps on the whole Title: leave out apostrophes, then lower the case and normalise.
- Then go through `text.split()`, which gives the Words. Turn each into its part of the Slug with the existing character loop, with `in_letter` set to `False` at the start of each Word (whitespace resets it today, and `split()` removes the whitespace; see D7). Skip a Word that gives nothing, such as "&".
- Add each part, with a hyphen before it unless it is the first, while the result has at most 50 characters. Stop at the first part that doesn't fit.
- If the first part that isn't empty has more than 50 characters, raise a `ValueError`, such as `title's first word is too long: a slug has at most 50 characters`. AC5's error and message stay the same.
- Put the 50 in one named constant.

| AC | Test location | Code |
| --- | --- | --- |
| AC1, AC2 | `tests/test_slugify.py`, existing tests | `slugify` in `textkit/__init__.py` |
| AC6 | `tests/test_slugify.py`, `test_001_ac6_…` | `slugify` in `textkit/__init__.py` |
| AC7 | `tests/test_slugify.py`, `test_001_ac7_…` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC6, AC2) End a long Slug at the last whole Word that fits. Test a Slug of exactly 50 characters, which stays whole, and one of 51, which loses its last Word and has no hyphen at the end.
- [ ] (AC6) Test the choices behind the rule: a Word with a hyphen or full stop inside it is kept or left out whole (D9), a later short Word doesn't fill the space (D12), and characters are counted, not bytes, after apostrophes are left out and accents joined (D11).
- [ ] (AC2) Test that a combining mark at the start of a Word, such as in `"a \u0301b"`, is still left out (D7), giving "a-b". It passes already, so see it fail once as `.claude/rules/coding.md` says.
- [ ] (AC7) Refuse a Title whose first Word is too long. Test a first Word of 50 characters, which is accepted, and one of 51; one after a Word with nothing to keep, such as "&"; and one with hyphens inside it (D9, D10). Check that the message names the limit.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A limit the Caller can set, or a way to switch it off (D8).
- Making shortened Slugs unique.
- `word_count`, and sharing code with it.
