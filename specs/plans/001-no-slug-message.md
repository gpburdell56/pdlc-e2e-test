# 001-no-slug-message: The error for a Title with no letters or digits has a fixed start

## Goal
When `slugify` refuses a Title because it has no letters or digits, its error message will start with the fixed text that AC5 gives. The user asked for this start; they gave no reason.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-no-slug-message.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC5 — A Title with no letters or digits is refused** (changed): the message in the code gets the fixed start and keeps its reason; the existing test expects the whole new message.

## Decisions
- **D13 — Only the message in AC5 has the fixed start** (added)

## Where to work
In `textkit/__init__.py`, `slugify` raises this error in its last `if not slug:` block. Change only the text there, to `No Slug for this Title: it has no letters or digits`. The other `ValueError`, for AC7, stays as it is.

In `tests/test_slugify.py`, `test_001_ac5_rejects_title_with_no_letters_or_digits` matches the whole message with a regular expression, for seven Titles. Change the expected message there; no new test is needed. `test_001_ac7_rejects_first_word_that_is_too_long` already matches the whole AC7 message, so it proves D13 unchanged.

| AC | Test location | Code |
| --- | --- | --- |
| AC5 | `tests/test_slugify.py`, `test_001_ac5_rejects_title_with_no_letters_or_digits` | `textkit/__init__.py`, `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [ ] (AC5) Change the message that `test_001_ac5_rejects_title_with_no_letters_or_digits` expects, see it fail on the old message, then change the message in `slugify`

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- The message for a first Word that is too long (AC7, D13)
- Which Titles are refused, and the type of the error
