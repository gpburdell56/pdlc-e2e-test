# 001-error-message: a fixed start for the error message of a refused Title

## Goal
When `slugify` refuses a Title, the Caller gets an error message with a fixed start that says no Slug was made, followed by the reason. The user asked for this start, word for word.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-error-message.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC4 — A Title with no letters or digits is refused** (changed): the message in the code needs the fixed start, and the test must check both the start and the reason after it. Which Titles are refused, and the error's type, stay the same.

## Decisions
- **D5 — A Title with no letters or digits raises a `ValueError`** (unchanged)
- **D10 — After the fixed start, the error message gives the reason, not the Title** (added)

## Where to work
The message is in the `raise ValueError(...)` line of `slugify`. Step 4 of the spec's Implementation section gives its full text. Extend the existing test `test_ac4_refuses_title_with_no_letters_or_digits`, which goes through several refused Titles with `subTest` and checks only the reason. `assertRaisesRegex` searches anywhere in the message, so the test must tie the fixed start to the beginning.

| AC | Test location | Code |
| --- | --- | --- |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC4) Make the existing AC4 test also check the fixed start of the message, see it fail on the current message, then change the message in `slugify`

## Definition of done
- [x] Every task above is ticked
- [x] Each acceptance criterion above has a passing test
- [x] Full test suite passes; lint and typecheck pass, if configured
- [x] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [x] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Which Titles are refused, and the type of the error
- The open lines about `001-slugs` in `specs/findings.md`
