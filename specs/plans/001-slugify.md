# 001-slugify: add `slugify`, which turns a Title into a Slug

## Goal
Callers need a Slug from a Title to use in a URL, and need to know at once when a Title has no letters or digits to make one from.

## Context
- **Size:** full — new capability
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests (Caller, Title, Slug)
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-slugify.md` finds it, and `git show <hash> -- specs/` shows what changed
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Title becomes a Slug** (added)
- **AC2 — Title with no letters or digits is rejected** (added)

## Decisions
- **D1 — Letters and digits from any script are kept**
- **D2 — A Title with no letters or digits raises `ValueError`**
- **D3 — Hyphen as the only separator**
- **D4 — Accent marks stay with their letter**

## Where to work
Add `slugify` to `textkit/__init__.py`, next to `word_count`, following its style (type hints, docstring). Add `tests/test_slugify.py` with `unittest`, following `tests/test_word_count.py` (`from textkit import slugify`).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC1) Tests that a Title gives its Slug: a plain Title (`"Hello World"` → `"hello-world"`), runs of punctuation and spaces collapse to one hyphen, leading and trailing punctuation or spaces leave no hyphen, digits are kept, uppercase is lowered, letters from other scripts are kept (D1, e.g. `"Café Ünïcode"` → `"café-ünïcode"`), and accent marks stay with their letter (D4: `"Cafe\u0301"` gives the same Slug as `"Café"`, and `"İstanbul"` gives no hyphen). Then add `slugify` to make them pass.
  - Red: (AC1) 8 test_ac1_* tests fail: stub returns an empty string
  - Green: (AC1) 8 test_ac1_* tests
- [x] (AC2) Tests that `slugify` raises `ValueError` for an empty Title, a Title of only spaces, a Title of only punctuation, and a Title of only combining marks. Then make them pass.
  - Red: (AC2) 4 test_ac2_* tests fail: no ValueError raised
  - Green: (AC2) 4 test_ac2_* tests

## Definition of done
- [x] Every task above is ticked
- [x] Each acceptance criterion above has a passing test
- [x] Full test suite passes; lint and typecheck pass, if configured
- [x] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- A length cap on Slugs, turning letters into ASCII, and making Slugs unique (the spec's Non-goals).
- Any change to `word_count`.
