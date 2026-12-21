# 001-error-message: say "No Slug for this Title:" when a Title is rejected

## Goal
When `slugify` rejects a Title with no letters or digits, its error message starts with "No Slug for this Title:". The Caller then gets a fixed, predictable opening it can recognise and show.

## Context
- **Size:** small — only AC2 changes; no decision, term or component does.
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC2 — Title with no letters or digits is rejected** (changed): the `ValueError` message must match AC2. Change the message in `slugify` to the one in the spec's Implementation, and make the AC2 tests check the start of the message as well as the exception type.

## Decisions
- **D2 — A Title with no letters or digits raises `ValueError`** (unchanged; this change only fixes how its message starts)

## Where to work
- `textkit/__init__.py`, `slugify`: the `raise ValueError(...)` currently reads "Title has no letters or digits to make a Slug from". Change it to the message the spec's Implementation gives. Leave the docstring's "Raises ValueError if the Title has no letters or digits." line as it is.
- `tests/test_slugify.py`: the four `test_ac2_*` tests use `assertRaises(ValueError)` only. Use `assertRaises(ValueError) as cm` and check that `str(cm.exception)` starts with "No Slug for this Title:", for each kind of Title (empty, only spaces, only punctuation, only combining marks).

| AC | Test location | Code |
| --- | --- | --- |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC2) Make the four AC2 tests also check that the message starts with "No Slug for this Title:" (red: the message starts with "Title has no letters"), then change the message in `slugify` (green).
  - Red: (AC2) 4 test_ac2_* tests fail: message starts with "Title has no letters or digits to make a Slug from"
  - Green: (AC2) 4 test_ac2_* tests

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- #87 (AC3 allows an empty Slug when a first group's letter has more than 50 combining marks): a separate AC3 change.
- Putting the Title itself in the message, or changing the exception type (D2).
- AC1 and AC3 behaviour.
