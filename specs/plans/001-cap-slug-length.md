# 001-cap-slug-length: Cap a Slug at 50 characters, cutting back to whole Runs

## Goal
`slugify` keeps every letter and digit of a Title, so a long Title gives a Slug too long for a tidy URL, and each Caller trims it in its own way. This change makes `slugify` return at most 50 characters and cut back to whole Runs, so every Caller gets the same short Slug for a Title.

## Context
- **Size:** full — changes D3 and a non-goal, replaces AC3, changes AC1, adds D7 and the glossary term Run
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests (Run, Slug, Title, Caller)
- **Stacks on:** none
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Title becomes a Slug** (changed): it applies only to Titles whose joined Runs make at most 50 characters. No code change for this alone; existing AC1 tests still hold, since all their Slugs are short.
- **AC3 — A long Slug is cut back to whole Runs** (changed, replaces "No length limit"): `slugify` must shorten Slugs over 50 characters. Remove `test_ac3_long_title_is_not_cut` and add tests for the rule.

## Decisions
- **D3 — A Slug is at most 50 characters, a fixed limit** (changed; it replaces "D3 — No length limit")
- **D7 — Shorten by dropping whole Runs; cut the first Run hard only when it alone is over 50** (added)
- **D4 — Reject with `ValueError`**, **D5 — NFC first**, **D6 — `str.isalnum()`** (unchanged; they constrain the work, see the spec)

## Where to work
- `textkit/slugs.py`, `slugify`: after building the list of Runs (and the `ValueError` check), add Runs from the first, joined by `"-"`, while the total length stays at most 50. If not even the first Run fits, return `runs[0][:50]`. Add a private module constant `_MAX_LENGTH = 50`; don't export it. Update the docstring: replace "There is no length limit." with the 50-character rule.
- `tests/test_slugs.py`, class `SlugifyTest`: follow its naming pattern, `test_acN_<what>`.

| AC | Test location | Code |
| --- | --- | --- |
| AC3 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC3) Replace `test_ac3_long_title_is_not_cut` with failing tests: a Title whose Slug is exactly 50 characters is unchanged; one of 51 characters is cut back to whole Runs with no trailing hyphen; a cut that would land just after a hyphen leaves no trailing hyphen; the `"ab3 " * 500` Title gives a Slug of at most 50 characters made of whole `ab3` Runs. Then add the shortening to `slugify` and `_MAX_LENGTH`.
- [ ] (AC3) Add a failing test for a first Run longer than 50 characters (e.g. `"a" * 60 + " b"` gives `"a" * 50`), then make it pass.
- [ ] (AC3) Add a test that letters outside ASCII count as one character each, including a decomposed accent that NFC joins (e.g. a Title of 50 `"é"` written as `"e\u0301"` gives a 50-character Slug, unchanged). Make it pass if it fails.
- [ ] (AC3) Update the `slugify` docstring to describe the 50-character rule; run the full suite.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready; without pull requests, the user is told which branch to merge.

## Out of scope
- A `max_length` parameter or any other configurable limit (D3).
- Making Slugs unique, such as with a hash suffix (non-goal).
- Changing how Runs are found, lowercased or normalized (AC1, AC2, D5, D6).
