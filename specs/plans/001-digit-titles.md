# 001-digit-titles: A Title of only digits keeps its digits

## Goal
A **Caller** can rely on a **Title** of only digits, such as "2026", giving a **Slug** of the same digits. The code already does this, but no criterion says so and no test proves it, so a later change could break it unnoticed.

## Context
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** `specs/components/text-cleaner.md` (used, not changed)
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-digit-titles.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** #131 001-slugs: no criterion says what a Title of only digits gives

## Acceptance criteria
- **AC8 — A Title of only digits keeps its digits** (added)
- **Text Cleaner G1 — Letters and digits are kept as they are** (relied on)
- **Text Cleaner G7 — A text whose first Word is too long is refused** (relied on): it still refuses a **Title** of more than 50 digits, through AC7

## Decisions
- **D14 — A Slug may be only digits** (added)

## Where to work
The behaviour is already there: `slugify` in `textkit/__init__.py` passes the lower-case **Title** to `_clean_text`, which keeps digits. No code change is expected. Add one test to `SlugifyTest` in `tests/test_slugify.py`, in the style of the tests around it.

| AC | Test location | Code |
| --- | --- | --- |
| AC8 | `tests/test_slugify.py`, `test_001_ac8_keeps_title_of_only_digits` | `slugify` in `textkit/__init__.py`, unchanged |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (AC8) Add `test_001_ac8_keeps_title_of_only_digits`: `slugify("2026")` gives `"2026"`. It will pass at once, so see it fail once as "Test first" in `.claude/rules/coding.md` says: make one small edit to `slugify` that breaks AC8, run the test, edit the code back at once and run the suite again.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it (none: #131 is an issue, not a line there)
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and `Closes #131`. `/build` then opens the pull request with the record.

## Out of scope
- Changing what `slugify`, `file_name` or the **Text Cleaner** does
- A criterion for a **Document Title** of only digits in 002-file-names
- The `apm.yml` line in `specs/findings.md`
