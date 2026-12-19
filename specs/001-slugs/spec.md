# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
`textkit.slugify` turns a Title into a Slug, such as `"Hello, World!"` into `"hello-world"`. A Caller uses it to build readable URLs, file names or identifiers. A Title with nothing usable in it raises an error instead of giving an empty string.

## Goals
- A Caller gets the same Slug for the same Title every time, with no setup.
- `slugify` never returns an empty string.
- Callers don't need their own slug code.

## Non-goals
- Making Slugs unique. Two Titles may give the same Slug; the Caller handles clashes.
- Capping the length of a Slug.
- Keeping letters that have no ASCII form, such as Chinese or Japanese characters.
- Choosing a separator other than a hyphen.

## User journey
1. **Caller** passes a Title to `slugify` and gets back a Slug of lowercase ASCII letters and digits, with single hyphens between groups → AC1
2. **Caller** passes a Title with accented letters and gets them as plain ASCII letters in the Slug → AC2
3. **Caller** passes a Title with apostrophes inside words and gets the words joined up, without a hyphen → AC3

**Alternatives and failures**
- The Title has no letters or digits that can be written in ASCII: the **Caller** gets a `ValueError`, catches it and asks for another Title → AC4

## Requirements & acceptance criteria

### AC1 — Lowercase ASCII groups joined by single hyphens
- **Given** a Title that still has ASCII letters or digits after accented letters are folded (AC2) and apostrophes are removed (AC3)
- **When** the Caller calls `slugify(title)`
- **Then** it returns those letters (in lower case) and digits in their original order
- **And** each run of any other characters between them becomes one hyphen
- **And** the result has no hyphen at the start or end

### AC2 — Accented letters become plain ASCII letters
- **Given** a Title with letters that Unicode splits into an ASCII letter plus accent marks, such as `é` or `Å`
- **When** the Caller calls `slugify(title)`
- **Then** each such letter appears in the Slug as that ASCII letter, in lower case
- **And** other non-ASCII characters, including letters that Unicode doesn't split this way such as `ø`, `ß` or `日`, are left out as if they were not there

### AC3 — Apostrophes are dropped
- **Given** a Title with a straight (`'`) or curly (`’`) apostrophe
- **When** the Caller calls `slugify(title)`
- **Then** the apostrophe is removed without leaving a hyphen, so `"Don't Panic"` gives `"dont-panic"`

### AC4 — No usable characters raises ValueError
- **Given** a Title with no ASCII letters or digits after accented letters are folded (AC2), such as `""`, `"   "`, `"!!!"` or `"日本語"`
- **When** the Caller calls `slugify(title)`
- **Then** it raises `ValueError` with the message `"Title has no ASCII letters or digits to make a slug from"`

## Decisions
- **D1 — Fold accented letters to ASCII and leave out what has no ASCII form.** Chosen over keeping Unicode letters in the Slug, or dropping all non-ASCII characters without folding, because ASCII Slugs work everywhere and `"Café"` should give `"cafe"`, not `"caf"`. *(Assumed (headless))*
- **D2 — Raise `ValueError` for a Title with no ASCII letters or digits.** Chosen over returning `""` or a stand-in such as `"untitled"`, because an empty or made-up result breaks URLs quietly further down. *(Assumed (headless))*
- **D3 — Drop apostrophes instead of treating them as separators.** Chosen over `"don-t-panic"` because `"dont-panic"` reads better. *(Assumed (headless))*
- **D4 — No length cap.** Chosen over an optional `max_length` parameter because no Caller needs one yet; one can be added alongside later. *(Assumed (headless))*
- **D5 — No type check on the Title.** Chosen over raising an explicit `TypeError` for non-`str` input, to match `word_count`; Python's own error is enough. *(Assumed (headless))*
- **D6 — Hyphen as the only separator, with no parameter.** Chosen over a `separator` parameter because hyphens are the common URL choice and a parameter can be added alongside later. *(Assumed (headless))*
- **D7 — `slugify(title: str) -> str` in `textkit/__init__.py`.** Chosen over a separate `textkit/slug.py` module or names like `to_slug`, because the package is one small module and `slugify` is the name developers look for. *(Assumed (headless))*

## Implementation

**Components used:** none

- **API:** `slugify(title: str) -> str` in `textkit/__init__.py`, with type hints and a docstring, next to `word_count`. Standard library only (`unicodedata`, `re`).
- **Flow:** remove `'` and `’`; apply Unicode NFKD to the Title and encode it to ASCII, ignoring what doesn't fit (this splits `é` into `e` plus an accent mark and drops the mark); lower-case; replace each run of characters outside `a-z0-9` with one hyphen; strip hyphens from both ends; raise `ValueError` if the result is empty.
- **Risks:** letters such as `ß`, `ø` and `ł` have no NFKD decomposition, so they are left out (`"Straße"` gives `"strae"`, `"Ørsted"` gives `"rsted"`). This follows D1 and AC2; a Caller who needs these letters spelled out needs a later change.
- **README:** `README.md` names `slugify` with a one-line example, as the constitution's definition of done requires.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
