# 001-title-to-slug: Turn a Title into a Slug

## Goal
Callers need a readable part of a URL made from a Title, by one set of rules. `textkit` gets a public function that does this.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-title-to-slug.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Letters and digits are kept in lower case** (added)
- **AC2 — Everything else becomes single hyphens** (added)
- **AC3 — How an accented letter is stored makes no difference** (added)
- **AC4 — Apostrophes are left out** (added)
- **AC5 — A Title with no letters or digits is refused** (added)

## Decisions
- **D1 — Every script counts**
- **D2 — Accents are kept**
- **D3 — What a letter or digit is**
- **D4 — Hyphen as separator**
- **D5 — Apostrophes are left out**
- **D6 — The name `slugify`**
- **D7 — Which combining marks are kept**

## Where to work
- Add `slugify(title: str) -> str` to `textkit/__init__.py`, beside `word_count`, with a one-line docstring. Leave `word_count` as it is.
- Import only `unicodedata` from the standard library.
- An order of steps that works:
  1. Remove both apostrophes.
  2. Lower the case, then apply `unicodedata.normalize("NFC", …)`. NFC must come last, because lowering can leave a letter and accent that have a one-character form: "J" with U+030C gives U+01F0.
  3. Keep each letter, each digit, and each combining mark (a `unicodedata.category` that starts with "M") that follows a letter, directly or after other marks (D7). `str.isalpha` rejects marks, so without this "हिन्दी" would fall apart.
  4. Join the kept runs with hyphens. If there are none, raise the `ValueError` with the message `title has no letters or digits`.
- Add `tests/test_slugify.py`, a `unittest.TestCase` in the style of `tests/test_word_count.py`. Name each test with its ids, such as `test_001_ac5_rejects_empty_title`.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC5 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC1, AC2) Add a `slugify` stub that returns a wrong value, then make plain Titles work: "Hello, World!" → "hello-world", "3.14" → "3-14", "snake_case" → "snake-case", and "  --Hi--  " → "hi"
- [x] (AC1) Keep letters, digits, accents and vowel signs of any script: "北京" → "北京", "Café" → "café", "हिन्दी" → "हिन्दी", "x²" → "x²"
- [x] (AC2) Treat a mark that follows no letter as another character: the keycap "1" U+FE0F U+20E3 followed by " way" → "1-way"
- [x] (AC3) Give one Slug for both stored forms: "Caf" U+00E9 and "Cafe" U+0301 → "caf" U+00E9, and "J" U+030C → U+01F0
- [x] (AC4) Leave out both apostrophes: "Don't Stop" and "Don’t Stop" → "dont-stop"
- [x] (AC5) Raise the `ValueError` and check its message, for "", "   ", "!?", "'", "½", "™" and a lone U+0301

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- The spec's Non-goals.
- A spec for `word_count`, or any change to it.
- The line about `apm.yml` in `specs/findings.md`.
