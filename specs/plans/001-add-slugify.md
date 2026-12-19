# 001-add-slugify: Turn a Title into a Slug

## Goal
Callers who build URLs from human-written Titles need one consistent way to turn a Title into a Slug, and a loud failure when a Title has nothing usable in it, instead of an empty Slug and a broken URL.

## Context
- **Size:** full — new capability (001-slugs) with new criteria, decisions and two glossary terms
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests (Caller, Title, Slug)
- **Stacks on:** none
- **What changed:** the spec change is the commit that added `specs/001-slugs/spec.md`; `git log --diff-filter=A -1 --format=%h -- specs/001-slugs/spec.md` finds it, and `git show <hash> -- specs/` shows what changed
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Title becomes a Slug** (added)
- **AC2 — Letters outside ASCII are kept** (added)
- **AC3 — No length limit** (added)
- **AC4 — A Title with no letters or digits is rejected** (added)

## Decisions
- **D1 — Keep letters and digits from every script, lowercased**
- **D2 — Every non-letter, non-digit character is a separator, apostrophes included**
- **D3 — No length limit**
- **D4 — Reject a Title with no letters or digits with `ValueError`**
- **D5 — Normalize the Title to Unicode NFC first**
- **D6 — A letter or digit is a character where `str.isalnum()` is true**

## Where to work
- Create `textkit/slugs.py` with `slugify(title: str) -> str`, with type hints and a docstring (constitution principles). Implement it as the Flow in the spec's Implementation section describes (D4–D6).
- Edit `textkit/__init__.py`: it defines `word_count` inline today. Add `from textkit.slugs import slugify` so Callers can `from textkit import slugify`. Leave `word_count` as it is.
- Create `tests/test_slugs.py` following the pattern of `tests/test_word_count.py` (`unittest.TestCase`, `from textkit import ...`). Use one test class with one or more test methods per AC, named after the AC (e.g. `test_ac1_...`).
- Examples to pin down each criterion (tests only):
  - AC1: `"Hello World"` → `"hello-world"`; `"a -- b!!"` → `"a-b"`; `"  --Hi--  "` → `"hi"`; `"Don't Panic"` → `"don-t-panic"`; `"snake_case"` → `"snake-case"`; `"2024"` → `"2024"`; an existing Slug such as `"already-a-slug"` stays the same.
  - AC2: `"Café"` → `"café"`; `"日本"` → `"日本"`; `"Cafe\u0301"` (decomposed) gives the same Slug as `"Caf\u00e9"`.
  - AC3: a Title of 1,000 or more letters and digits gives a Slug with all of them.
  - AC4: `""`, `"   "` and `"!!!"` each raise `ValueError`, and the message contains `"no letters or digits"`.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC2 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC3 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC4 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC1) Write failing tests for AC1 in `tests/test_slugs.py`; create `textkit/slugs.py` with `slugify` and export it from `textkit/__init__.py`, until they pass.
- [x] (AC4) Write failing tests for a Title with no letters or digits; raise `ValueError` as the spec's Implementation says (D4).
- [ ] (AC2) Write tests for letters outside ASCII, including the decomposed `"Cafe\u0301"` case, which should fail; add NFC normalization (D5) until they pass.
- [ ] (AC3) Write a test for a long Title; it should already pass. Confirm that no limit exists.
- [ ] Check that `slugify` has a docstring and type hints and that `python3 -m unittest` passes in full.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready; without pull requests, the user is told which branch to merge.

## Out of scope
- Making Slugs unique, such as with number suffixes (non-goal).
- A length limit or a parameter for one (D3).
- Turning non-ASCII letters into ASCII (non-goal).
- Any change to `word_count`.
