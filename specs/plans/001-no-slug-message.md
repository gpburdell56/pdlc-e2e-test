# 001-no-slug-message: the error for a Title with no letters or digits starts with "No Slug for this Title:"

## Goal
When `slugify` rejects a **Title** with no letters or digits, its `ValueError` message starts with `No Slug for this Title:`, so a **Caller** can recognise the error and a reader can see at once what failed.

## Context
- **Size:** small — only AC3 changes; no decision, glossary term or component does.
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-no-slug-message.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC3 — A Title with no letters or digits is rejected** (changed): the AC3 tests check the start of the error message as well as the error type, and the message in `slugify` changes to match AC3.

## Decisions
- **D3 — Raise `ValueError` for a Title with no letters or digits** (unchanged; the error type stays `ValueError`).

## Where to work
- `textkit/__init__.py`, `slugify`: the `raise ValueError("the Title has no letters or digits")` line. Change the message to start with `No Slug for this Title:` and go on to say the **Title** has no letters or digits, for example `No Slug for this Title: it has no letters or digits`. Update the docstring if it describes the message.
- `tests/test_slugify.py`: the four `test_ac3_*` tests use `assertRaises(ValueError)`. Check the message start too, for example with `assertRaisesRegex(ValueError, r"^No Slug for this Title:")` or by checking `str(cm.exception).startswith(...)`.

| AC | Test location | Code |
| --- | --- | --- |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC3) Make the AC3 tests check that the `ValueError` message starts with `No Slug for this Title:` (they fail against the current message), then change the message in `slugify` so they pass.
  - Red: (AC3) 4 test_ac3_* tests fail: "^No Slug for this Title:" does not match "the Title has no letters or digits"
  - Green: (AC3) 4 test_ac3_* tests

## Definition of done
- [x] Every task above is ticked
- [x] Each acceptance criterion above has a passing test
- [x] Full test suite passes; lint and typecheck pass, if configured
- [x] The acceptance review is done and its BLOCKERs are fixed
- [x] Every public function has a docstring that says what it returns

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Changing the error type, or what counts as a letter or digit (D3, D4).
- Specifying any part of the message after the prefix.
- AC1, AC2, AC4 and AC5.
