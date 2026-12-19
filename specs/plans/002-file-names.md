# 002-file-names: Safe, unique file names from a Title

## Goal
Callers that save documents under their Titles get one call, `file_name`, that makes a safe File name in the Title's own case and never matches a file already in the folder. The rules for reading and shortening Runs move into a shared component, Run splitting, so Slugs and File names read a Title the same way.

## Context
- **Size:** full — a new capability with new glossary terms, a new component shared with 001-slugs, and a revision of 001-slugs to use it
- **Capability spec:** `specs/002-file-names/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Other capability spec changed:** `specs/001-slugs/spec.md` (AC1–AC3 point to the component; D2, D5, D6 and D7 moved to it). The behaviour of `slugify` does not change
- **Component specs:** `specs/components/run-splitting.md` (new)
- **Glossary:** `specs/glossary.md`; use its names in code and tests (Existing names, File name, Run, Run splitting, Title)
- **Stacks on:** none
- **What changed:** the spec change is the `/spec` commit on this branch, after the `/idea` commit; `git log --format=%h -1 origin/main..HEAD -- specs/002-file-names/spec.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **Run splitting G1 — Reading Runs** (added)
- **Run splitting G2 — Fitting Runs within a limit** (added)
- **002 AC1 — Title becomes a File name** (added)
- **002 AC2 — A long File name is cut back to whole Runs** (added)
- **002 AC3 — The extension is added at the end** (added)
- **002 AC4 — An unsafe extension is rejected** (added)
- **002 AC5 — The File name avoids the Existing names** (added)
- **002 AC6 — A Title with no letters or digits is rejected** (added)
- **001 AC1 — Title becomes a Slug** (changed, wording only): refers to G1. No test changes; `slugify` uses `split_runs`
- **001 AC2 — Letters outside ASCII are kept** (changed, wording only): refers to G1. No test changes
- **001 AC3 — A long Slug is cut back to whole Runs** (changed, wording only): refers to G2. No test changes; `slugify` uses `fit_runs`

## Decisions
- **Run splitting D1 — Normalize to NFC** (was 001 D5)
- **Run splitting D2 — `str.isalnum()` defines a letter or digit** (was 001 D6)
- **Run splitting D3 — Every other character is a separator** (was 001 D2)
- **Run splitting D4 — Lowercase after NFC, before splitting** (keeps `slugify`'s order of steps)
- **Run splitting D5 — Drop whole Runs; hard-cut only an over-long first Run** (was 001 D7)
- **002 D1 — The Caller passes the Existing names**
- **002 D2 — Keep the Title's case; join with underscores**
- **002 D3 — `_N` suffix before the extension**
- **002 D4 — Compare after NFC and `casefold()`**
- **002 D5 — Optional, checked extension**
- **002 D6 — At most 50 characters before the extension, suffix included**
- **002 D7 — Reject a Title with no letters or digits**
- **001 D1, D3, D4** — unchanged; 001 D2, D5, D6 and D7 moved to the component

## Where to work

| AC / G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_runs.py` (new) | `textkit/_runs.py` `split_runs` (new) |
| G2 | `tests/test_runs.py` (new) | `textkit/_runs.py` `fit_runs` (new) |
| 001 AC1–AC4 | `tests/test_slugs.py` (unchanged, must stay green) | `textkit/slugs.py` `slugify` |
| 002 AC1–AC6 | `tests/test_file_names.py` (new) | `textkit/file_names.py` `file_name` (new) |

- Follow the pattern in `textkit/slugs.py` (module constant `_MAX_LENGTH = 50`, error message built with `!r`) and `tests/test_slugs.py` (`unittest.TestCase`, one test method per example).
- Export `file_name` from `textkit/__init__.py`, next to `slugify` and `word_count`. Don't export `split_runs` or `fit_runs`.
- The flows for `split_runs`, `fit_runs`, `slugify` and `file_name` are in the Implementation sections of the component and the two capability specs.

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (G1) Tests and code for `split_runs` in `textkit/_runs.py`: Runs in order, NFC (both forms of an accent), `lower` flag, non-ASCII kept, underscores and punctuation separate, empty list for no letters or digits
- [x] (G2) Tests and code for `fit_runs`: fits whole Runs, exact limit, over-long first Run cut hard, any joiner
- [ ] (001 AC1–AC4) Refactor `slugify` to use `split_runs(title, lower=True)` and `fit_runs(runs, "-", _MAX_LENGTH)`; `tests/test_slugs.py` stays green without changes
- [ ] (AC1, AC6) `file_name` in `textkit/file_names.py`, exported from `textkit`: Runs in original case joined by `_`; `ValueError` with the Title's `repr` for no letters or digits
- [ ] (AC2) Long Titles cut back to 50 characters
- [ ] (AC3, AC4) The `extension` argument: added at the end, not counted toward 50; `ValueError` with the extension's `repr` for an invalid one (`"md"`, `"."`, `".tar.gz"`, `"./x"`)
- [ ] (AC5) The `existing` argument: `_2`, `_3`, … before the extension; matching ignores case and accent form; the suffix shortens the Runs when needed so the part before the extension stays within 50

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion and guarantee above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready; without pull requests, the user is told which branch to merge.

## Out of scope
- Names reserved on some systems (`CON`, `NUL`) and extensions with more than one dot (Non-goals in the 002 spec).
- Any change to how `slugify` behaves.
- Listing folders or any other I/O.
