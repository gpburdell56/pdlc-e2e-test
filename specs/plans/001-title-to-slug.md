# 001-title-to-slug: turn a Title into a Slug

## Goal
A Caller needs a readable Slug for a page's web address, and `textkit` has no function that makes one from a Title.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-title-to-slug.md` finds it, and `git show <hash> -- specs/` shows what changed
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Letters and digits are kept in lower case** (added)
- **AC2 — Everything else becomes a single hyphen** (added)
- **AC3 — Letters of every language are kept** (added)
- **AC4 — A Title with no letters or digits is refused** (added)

## Decisions
- **D1 — Keep the letters of every language**
- **D2 — An apostrophe becomes a hyphen**
- **D3 — What counts as a letter or digit**
- **D4 — The function's name and signature**
- **D5 — A Title with no letters or digits raises a `ValueError`**

## Where to work
Add `slugify` to `textkit/__init__.py`, following `word_count` there: type hints and a one-line docstring, as the constitution asks. The spec's Implementation section gives the steps. Create `tests/test_slugify.py` in the style of `tests/test_word_count.py`: one `unittest.TestCase` that imports from `textkit`.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC1) Add a stub `slugify` that returns a wrong value, then test and build keeping letters and digits in lower case.
- [x] (AC2) Test and build the hyphens: spaces, punctuation, an apostrophe, underscores, a run of mixed characters, and such characters at the start and end.
- [x] (AC3) Test and build other languages: an accented letter stored both ways (`"\u00e9"` and `"e\u0301"`), `日本語`, `हिन्दी`, and a character such as `²`.
- [x] (AC4) Test and build the `ValueError` and its message: an empty Title, only spaces, only punctuation, and a combining mark with no letter before it (`"\u0301"`).

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Everything under **Non-goals** in the spec.
- Any change to `word_count`.
- The `apm.yml` line in `specs/findings.md`.
