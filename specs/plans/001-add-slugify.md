# 001-add-slugify: Turn a title into a URL slug

<!-- specs/plans/001-add-slugify.md, on branch spec/001-add-slugify. This plan hands the work from /spec to
     /build; the spec on the same branch says what the behaviour is. /build ticks the boxes as it goes and
     deletes this file in its last commit. -->

## Goal
Callers that build URLs, file names or anchors from titles get one dependable `slugify` function instead of writing their own regex. It gives a predictable **Slug**, and it raises `ValueError` instead of returning an empty string, which would build a broken URL.

## Context
- **Size:** full — this creates capability 001 (slugify) with new criteria, decisions and two glossary terms.
- **Capability spec:** `specs/001-slugs/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** none
- **Glossary:** `specs/glossary.md`; use its names (**Caller**, **Title**, **Slug**, **Text**) in code and tests
- **Stacks on:** none
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/001-slugs/spec.md` finds it, and `git show <hash> -- specs/` shows what changed
- **Fixes findings:** none

## Acceptance criteria
- **AC1 — Slug rule** (added)
- **AC2 — Accents are folded** (added)
- **AC3 — Nothing to keep is an error** (added)

## Decisions
- **D1 — Fold accents, treat other non-ASCII characters as separators**
- **D2 — Every character that isn't an ASCII letter or digit is a separator, apostrophes included**
- **D3 — Raise `ValueError` when nothing is left**
- **D4 — No length limit**

## Where to work
- Create `textkit/slug.py` with `slugify(title: str) -> str`, with type hints and a docstring. Follow the flow in the spec's Implementation section (NFD, drop combining marks, lowercase, `re.sub(r"[^a-z0-9]+", "-", ...)`, strip hyphens, raise if empty). Don't use `encode("ascii", "ignore")`: it joins words around a non-ASCII letter (see the Risk line in the spec).
- `textkit/__init__.py` holds `word_count` directly. Add `from textkit.slug import slugify` and `__all__ = ["word_count", "slugify"]`, and keep `word_count` where it is.
- Create `tests/test_slugify.py` as a `unittest.TestCase`, importing `from textkit import slugify`, in the style of `tests/test_word_count.py`.
- `README.md`: add a short list of public functions, with one line each for `word_count` and `slugify` (constitution: definition of done addition).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |

Examples for the tests: AC1: `"Hello, World!"` → `"hello-world"`, `"a  --  b"` → `"a-b"`, `"--Hi--"` → `"hi"`, `"2026"` → `"2026"`, `"Don't stop"` → `"don-t-stop"`, a **Slug** passed back in (`"hello-world"`) is returned unchanged. AC2: `"Café"` → `"cafe"`, `"ÜBER"` → `"uber"`, `"a日b"` → `"a-b"`, `"Ωmega"` → `"mega"`, `"x²"` → `"x"`, `"ﬁle"` → `"le"`. AC3: `""`, `"   "`, `"!?"`, `"日本"` each raise `ValueError` whose message contains `"no ASCII letters or digits"`.

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Don't change the specs or work outside this plan's scope: if the spec looks wrong or a decision gets in the way, stop and tell the user. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
- [ ] (AC1) Write failing tests for the slug rule, then add `textkit/slug.py` `slugify` and export it from `textkit`
- [ ] (AC2) Write failing tests for accent folding and other non-ASCII characters as separators, then make them pass
- [ ] (AC3) Write failing tests for a **Title** with no ASCII letters or digits, then raise `ValueError` with the message
- [ ] (AC1–AC3) List `word_count` and `slugify` in `README.md`, one line each

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
- [ ] Every public function is listed in `README.md` with a one-line description

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, workarounds, findings, and `Closes #N` for each finding above. The pull request `/spec` opened as a draft gets the record and is marked ready.

## Out of scope
- A `max_length` option (D4); it would be its own change.
- Keeping non-ASCII letters in the **Slug** (D1).
- Checking the type of the argument.
- Any change to `word_count` beyond listing it in `README.md`.
