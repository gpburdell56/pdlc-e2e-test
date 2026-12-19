# 001-slug-length-cap: Cap a Slug at 50 characters on a word boundary

<!-- specs/plans/001-slug-length-cap.md, on branch spec/001-slug-length-cap. This plan hands the work from
     /spec to /build; the spec on the same branch says what the behaviour is. /build ticks the boxes as it
     goes and deletes this file in its last commit. -->

## Goal
`slugify` currently returns a **Slug** as long as its **Title**. **Callers** that put **Slugs** in URL paths, file names or fixed-size columns need short **Slugs**, and they should not have to cut them mid-word themselves. `slugify` will return at most 50 characters, cut after the last whole **Slug word** that fits.

## Context
- **Size:** full — reverses decision D4 and the "maximum Slug length" non-goal, changes AC1, adds AC4, D5 and the glossary term **Slug word**
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names in code and tests (**Slug**, **Slug word**, **Title**, **Caller**)
- **Stacks on:** none
- **What changed:** `git diff origin/main...HEAD -- specs/001-slugs specs/glossary.md` shows the spec change, old wording included
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Slug rule** (changed): its Then clause now defers to AC4 for results over 50 characters. The existing AC1 tests stay as they are (all their results are short); no code change beyond AC4's.
- **AC4 — A Slug is at most 50 characters** (added)

## Decisions
- **D4** (changed; it replaces "no length limit"), **D5** (added); D1–D3 unchanged.

## Where to work

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` (existing tests, unchanged) | `textkit/slug.py` `slugify` |
| AC4 | `tests/test_slugify.py`, new `test_ac4_*` methods in `SlugifyTest` | `textkit/slug.py` `slugify` |

- `textkit/slug.py`: add a module constant `MAX_SLUG_LENGTH = 50`. In `slugify`, after the empty check, if `len(slug) > MAX_SLUG_LENGTH`: take `slug[:MAX_SLUG_LENGTH + 1]`, cut at its last hyphen; if it has no hyphen, take `slug[:MAX_SLUG_LENGTH]`. Update the docstring to mention the 50-character limit.
- `README.md`: update the one-line description of `slugify` to mention the 50-character limit.
- Follow the existing test style: one `unittest` method per example, named `test_ac<N>_<what>`.

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [x] (AC4) Test: a **Slug** of exactly 50 characters comes back whole.
- [x] (AC4) Test: a long **Title** whose cut would fall mid-word gives the leading whole **Slug words** that fit, with no hyphen at the end, at most 50 characters. Make it pass with the cut in `slugify`.
- [x] (AC4) Test: a cut that falls right on a hyphen (a **Slug word** ends at character 50, then a hyphen) keeps that word and drops the hyphen.
- [ ] (AC4, D5) Test: a first **Slug word** longer than 50 characters (letters, and a long run of digits) gives its first 50 characters.
- [ ] (AC4, AC2) Test: a long **Title** with accented letters is folded before the length is measured, e.g. accented words that make a 50-character **Slug** only once folded.
- [ ] (AC4) Test: a **Title** of thousands of characters gives a **Slug** of at most 50 characters.
- [ ] (AC4) Update the `slugify` docstring and its line in `README.md` to mention the 50-character limit.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function is listed in `README.md` with a one-line description

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready.

## Out of scope
- An optional `max_length` parameter or any length the **Caller** chooses (a separate change, per D4).
- Any change to separators, accent folding or the error for a **Title** with nothing to keep (AC1–AC3 behaviour for short **Slugs**).
