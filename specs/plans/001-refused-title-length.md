# 001-refused-title-length: The error for a refused Title says how many characters it has

## Goal
When `slugify` refuses a Title, the error also says how many characters the Title has. A Caller can then tell an empty Title from a long one made only of symbols.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** `specs/components/title-joiner.md` (used, not changed)
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-refused-title-length.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** `#120 Say how long the Title was when there is no Slug for it`; no line of `specs/findings.md`

## Acceptance criteria
- **AC4 — A Title with no letters or digits is refused** (changed): the message gains the number of characters at its end. The code adds it to the `ValueError`, and the test checks it.
- **G4 of the Title Joiner — A Title with no letters or digits gives an empty result** (relied on)

## Decisions
- **D5 — A Title with no letters or digits raises a `ValueError`**
- **D10 — What the error message gives** (changed: before, the message gave the reason alone)
- **D11 — Which characters the number counts** (added)
- **D12 — How the message gives the number** (added)

## Where to work
In `slugify`, the `title` parameter is never reassigned, so its length is still available where the error is raised. Extend the existing test for AC4, which goes through several Titles with `subTest`.

| AC | Test location | Code |
| --- | --- | --- |
| AC4 | `test_ac4_refuses_title_with_no_letters_or_digits` in `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [ ] (AC4) Make the test for refused Titles expect the number of characters at the end of the message, then add it to the error in `slugify`. Cover an empty Title, one character, only spaces, a long Title of symbols, and a Title with symbols between spaces. Keep the Titles the test already has.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- The error of `file_name` for the same Titles (AC3 of `specs/002-file-names/spec.md`). The issue asks only about Slugs; `specs/findings.md` has a line for it.
- The other lines of `specs/findings.md` about `001-slugs`: the first two steps of its user journey, and the last line of its AC3.
