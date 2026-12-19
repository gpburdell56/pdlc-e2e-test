# 001-error-names-title: the error for a Title with no letters or digits shows the Title

## Goal
When `slugify` rejects a Title that has no letters or digits, the Caller sees which Title it was in the error message, so a failure in a batch or a log can be traced back to its input.

## Context
- **Size:** small — only AC4 changes; no decision, term or component does
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **Stacks on:** none
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/001-error-names-title.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC4 — A Title with no letters or digits is rejected** (changed; see AC4 and Implementation in `specs/001-slugs/spec.md`): Extend the three existing AC4 tests to check that the message contains `repr` of their Title, and add one test with a Title that NFC normalization changes, `"\u037e"` (Greek question mark, which NFC turns into `";"`), to prove the message shows the Title as given: it contains `repr("\u037e")` and not `repr(";")`.

## Decisions
- **D4 — Reject a Title with no letters or digits with `ValueError`** (unchanged; this change only adds the Title to the message)
- **D5 — Normalize the Title to Unicode NFC before reading it** (the message uses the Title before this step)

## Where to work
- `textkit/slugs.py`, `slugify`: change the `raise` to `ValueError(f"title has no letters or digits: {title!r}")`, using the `title` argument, not the normalized `text`. Update the docstring's `Raises:` line to say the message includes the Title.
- `tests/test_slugs.py`: tests `test_ac4_rejects_empty_title`, `test_ac4_rejects_whitespace_only_title`, `test_ac4_rejects_punctuation_only_title` use `assertRaisesRegex(ValueError, "no letters or digits")`. Keep that check and add a check that `repr(title)` is in `str(err)` (use `with self.assertRaises(ValueError) as cm:` and `self.assertIn(repr(title), str(cm.exception))`, or `re.escape(repr(title))` with `assertRaisesRegex`).

| AC | Test location | Code |
| --- | --- | --- |
| AC4 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC4) Extend the three AC4 tests to assert the message contains `repr` of the Title; see them fail
- [x] (AC4) Add a test with `"\u037e"` asserting the message contains `repr("\u037e")`, the Title as given, and not `repr(";")`, its NFC form; see it fail
- [x] (AC4) Change the `raise` in `slugify` to include `repr(title)`; update the docstring; full suite passes

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready; without pull requests, the user is told which branch to merge.

## Out of scope
- AC1–AC3 and their tests.
- Any other change to the message wording, or a custom exception type.
