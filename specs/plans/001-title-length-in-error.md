# 001-title-length-in-error: The error for a Title with no letters or digits says how long the Title is

## Goal
When `slugify` refuses a **Title** because it has no letters or digits, its error will also say how many characters the **Title** has. A **Caller** can then tell an empty **Title** from a long one made only of symbols.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** `specs/components/text-cleaner.md` (used, not changed)
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-title-length-in-error.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** #132 Say how long the Title was when there is no Slug for it

## Acceptance criteria
- **AC5 — A Title with no letters or digits is refused** (changed): the message in `slugify` also gives the number of characters; the test of AC5, which matches the whole message, has to expect that number for each of its Titles.
- **AC7 — A Title whose first Word is too long is refused** (relied on): its message and its test stay as they are.
- **Text Cleaner G6 — A text with no letters or digits is refused** (relied on)

## Decisions
- **D13 — Only the message in AC5 has to start with "No Slug for this Title:"** (unchanged; the start stays)
- **D15 — The number in AC5 counts every character of the Title as the Caller passed it** (added)
- **D16 — Only the message in AC5 says how many characters the Title has** (added)

## Where to work
In `textkit/__init__.py`, `slugify` catches `_NoLettersOrDigits` and raises the `ValueError` of AC5. Add the number there, from `len(title)`: `title` is still what the **Caller** passed, while the lower-case text goes only to `_clean_text`. `_clean_text` and `_NoLettersOrDigits` need no change.

Suggested message, which reads well for every number, 1 included: `No Slug for this Title: it has no letters or digits (length in characters: 3)`.

In `tests/test_slugify.py`, `test_001_ac5_rejects_title_with_no_letters_or_digits` loops over Titles with one fixed message. Pair each Title with its number of characters, and escape the brackets in the pattern.

| AC | Test location | Code |
| --- | --- | --- |
| AC5 | `tests/test_slugify.py`, `test_001_ac5_rejects_title_with_no_letters_or_digits` | `slugify` in `textkit/__init__.py` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC5) Change the test of AC5 to expect the number of characters, and see it fail on the message. Keep its Titles, which include an empty one (0), one of only spaces (3) and an apostrophe (1). Add two: a long one made only of symbols, and a symbol stored as several characters, such as the keycap emoji `"#\ufe0f\u20e3"` (3). Then add the number to the message in `slugify`.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it (none: the change fixes only the issue)
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- The message of AC7 (D16).
- `file_name` and its messages (capability 002): the issue asks only about a **Title** and its **Slug**.
