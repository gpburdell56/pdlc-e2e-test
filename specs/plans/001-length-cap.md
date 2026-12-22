# 001-length-cap: limit a Slug to 50 characters

## Goal
A Caller will get a Slug of at most 50 characters, however long the Title is, cut at a hyphen where there is one (D6, D7). Today a long Title gives a Slug just as long, which makes an unwieldy web address.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-length-cap.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Letters and digits are kept in lower case** (changed): holds up to the limit in AC5. Its tests use short Titles and stay as they are.
- **AC2 — Everything else becomes a single hyphen** (changed): holds up to the limit in AC5. Its tests use short Titles and stay as they are.
- **AC3 — Letters of every language are kept** (changed): holds up to the limit in AC5. Its tests use short Titles and stay as they are.
- **AC5 — A Slug has at most 50 characters** (added)

## Decisions
- **D2 — An apostrophe becomes a hyphen like any other character** (unchanged)
- **D6 — A long Slug is cut at a hyphen, wherever that hyphen came from**
- **D7 — When the first 50 characters have no hyphen to cut at, the Slug is cut at exactly 50**
- **D8 — The limit counts the characters of the Slug as Python's `len` does**
- **D9 — The limit is always 50**

This change replaces no decision. It removes the non-goal of limiting the length of a Slug.

## Where to work
Change `slugify` in `textkit/__init__.py`, after the check that raises the `ValueError`. Add tests to `SlugifyTest` in `tests/test_slugify.py`, named `test_ac5_…` like the ones there.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` (no change) | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` (no change) | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` (no change) | `slugify` in `textkit/__init__.py` |
| AC5 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC5) Cut a Slug of more than 50 characters at a hyphen. Test a Slug whose 50th character falls inside a run of letters, one with a hyphen in place 50, one with a hyphen in place 51 (the first 50 characters are all kept), one of exactly 50 characters with hyphens in it (unchanged), and one where the cut falls at the hyphen that an apostrophe gave (D6).
- [x] (AC5) Cut a Slug at 50 characters when no hyphen leaves 50 or fewer in front of it. Test one unbroken run of more than 50 letters, a run of more than 50 letters followed by a space and more letters, and a long Japanese Title. Test a Title whose length differs from its Slug's, such as one with accents stored as separate characters, to show that the Slug is what is counted (D8).

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A parameter that sets the limit (D9).
- Making cut Slugs unique (a non-goal in the spec).
- The two `001-slugs` lines in `specs/findings.md`, on invisible characters and on combining marks.
