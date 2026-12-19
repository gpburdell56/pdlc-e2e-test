# 001-error-shows-title: the "nothing to keep" error shows the Title

## Goal
When `slugify` raises `ValueError` because a **Title** has no ASCII letters or digits, the **Caller** can see from the message which **Title** caused it, without having to log the input separately.

## Context
- **Size:** small — only AC3 changes (its error message must include the **Title**); no decision, glossary term or component changes.
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **Stacks on:** none
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-error-shows-title.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC3 — Nothing to keep is an error** (changed): see `specs/001-slugs/spec.md` AC3. Code: the message in `slugify` gains the **Title**. Tests: the AC3 helper also checks for the **Title** in the message, and one more AC3 test covers a **Title** that accent folding would change.

## Decisions
- **D3 — Raise `ValueError` when nothing is left** (unchanged; this change only adds to its message)

## Where to work
- `textkit/slug.py`, `slugify`: change the `raise ValueError(...)` to the message in the spec's Implementation flow. Quote the `title` parameter, not `decomposed`, `unaccented` or the lowercased text.
- `tests/test_slugify.py`: the helper `assert_no_ascii_error` (line 42) is used by four AC3 tests (`""`, `"   "`, `"!?"`, `"日本"`, lines 47–57). After its existing `assertIn`, add `self.assertIn(repr(title), str(caught.exception))`. Add `test_ac3_lone_combining_accent_raises`, calling `self.assert_no_ascii_error("\u0301!")`: accent folding drops the combining accent, so this test proves the message quotes the original **Title**, not a changed form.
- `textkit/slug.py` docstring: if it fits in one phrase, say the message shows the **Title**.

| AC | Test location | Code |
| --- | --- | --- |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC3) In `tests/test_slugify.py`, add the `repr(title)` check to `assert_no_ascii_error` and add `test_ac3_lone_combining_accent_raises`; run them and see the AC3 tests fail because the message lacks the **Title**.
- [x] (AC3) In `textkit/slug.py`, change the message as the spec's Implementation says; run the full suite green.
- [x] (AC3) If it fits in one phrase, update the `slugify` docstring to say the message shows the **Title**; `README.md` needs no change unless its one-line description mentions the message.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function is listed in `README.md` with a one-line description

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready; without pull requests, the user is told which branch to merge.

## Out of scope
- Any change to which **Titles** raise (AC1, AC2, AC4 and D1–D5 stay as they are).
- A custom exception type, or shortening a long **Title** in the message.
