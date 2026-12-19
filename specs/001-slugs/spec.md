# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
`textkit.slugify` turns a Title into a Slug, such as `"Hello, World!"` into `"hello-world"`. A Caller uses it to build readable URLs, file names or identifiers. A Caller with a length limit can ask for a Slug of at most a given number of characters, and gets one that ends on a whole group. A Title with nothing usable in it raises an error instead of giving an empty string.

## Goals
- A Caller gets the same Slug for the same Title every time, with no setup.
- `slugify` never returns an empty string.
- Callers don't need their own slug code, including code to shorten a Slug.

## Non-goals
- Making Slugs unique. Two Titles may give the same Slug, including two long Titles that differ only after the cap; the Caller handles clashes.
- A default length cap. A Slug is capped only when the Caller asks.
- Keeping letters that have no ASCII form, such as Chinese or Japanese characters.
- Choosing a separator other than a hyphen.

## User journey
1. **Caller** passes one argument, a Title such as `"Hello, World!"`, to `slugify`, and gets back one `str`, a Slug such as `"hello-world"`: the Title's ASCII letters in lower case and its digits, with a single hyphen in place of each run of other characters → AC1
2. **Caller** passes a Title with accented letters and gets them as plain ASCII letters in the Slug → AC2
3. **Caller** passes a Title with apostrophes inside words and gets the words joined up, without a hyphen → AC3
4. **Caller** passes a long Title with a maximum length, such as `max_length=50`, and gets a Slug of at most that many characters that ends on a whole group → AC5

**Alternatives and failures**
- The Title has no letters or digits that can be written in ASCII: the **Caller** gets a `ValueError` whose message shows that Title, catches it and asks for another Title → AC4
- The first group of the Slug alone is longer than the maximum length: the **Caller** gets that group cut to the maximum length → AC6
- The **Caller** passes a maximum length below 1: they get a `ValueError` → AC7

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
- **When** the Caller calls `slugify(title)`, or `slugify(title, max_length=n)` with `n` of 1 or more
- **Then** it raises `ValueError` whose message is `"Title has no ASCII letters or digits to make a slug from: "` followed by `repr(title)`, the Title as given, so `"!!!"` gives `Title has no ASCII letters or digits to make a slug from: '!!!'` and `""` gives `Title has no ASCII letters or digits to make a slug from: ''`

### AC5 — A capped Slug keeps the leading whole groups that fit
- **Given** a Title whose Slug under AC1–AC3 has a first group of `n` characters or fewer, and a maximum length `n` of 1 or more
- **When** the Caller calls `slugify(title, max_length=n)`
- **Then** if that Slug has `n` characters or fewer, it is returned unchanged
- **And** otherwise it returns the most leading whole groups of that Slug that fit in `n` characters, joined by single hyphens, with no hyphen at the end

### AC6 — A first group longer than the maximum length is cut
- **Given** a Title whose Slug under AC1–AC3 has a first group longer than the maximum length `n`
- **When** the Caller calls `slugify(title, max_length=n)`
- **Then** it returns the first `n` characters of that group

### AC7 — A maximum length below 1 raises ValueError
- **Given** any Title and a maximum length below 1, such as `0` or `-5`
- **When** the Caller calls `slugify(title, max_length=n)`
- **Then** it raises `ValueError` with the message `"max_length must be 1 or more"`, before the Title is checked

## Decisions
- **D1 — Fold accented letters to ASCII and leave out what has no ASCII form.** Chosen over keeping Unicode letters in the Slug, or dropping all non-ASCII characters without folding, because ASCII Slugs work everywhere and `"Café"` should give `"cafe"`, not `"caf"`. *(Assumed (headless))*
- **D2 — Raise `ValueError` for a Title with no ASCII letters or digits.** Chosen over returning `""` or a stand-in such as `"untitled"`, because an empty or made-up result breaks URLs quietly further down. *(Assumed (headless))*
- **D3 — Drop apostrophes instead of treating them as separators.** Chosen over `"don-t-panic"` because `"dont-panic"` reads better. *(Assumed (headless))*
- **D4 — A length cap only when the Caller asks, at a maximum length the Caller chooses; a maximum below 1 raises `ValueError`.** Chosen over always capping at 50, because that would change the Slugs Callers get today, which the constitution's *Backwards compatible* principle forbids; over a hidden default such as 50, because Callers' limits differ; and over treating a maximum below 1 as "no cap", because that hides a Caller's mistake. *(Assumed (headless))*
- **D5 — No type check on the Title or the maximum length.** Chosen over raising an explicit `TypeError` for a non-`str` Title or a non-`int` maximum length, to match `word_count`; Python's own error is enough. *(Assumed (headless))*
- **D6 — Hyphen as the only separator, with no parameter.** Chosen over a `separator` parameter because hyphens are the common URL choice and a parameter can be added alongside later. *(Assumed (headless))*
- **D7 — `slugify(title: str, *, max_length: int | None = None) -> str` in `textkit/__init__.py`.** Chosen over a separate `textkit/slug.py` module or names like `to_slug`, because the package is one small module and `slugify` is the name developers look for; and over a positional `max_length`, because `slugify(title, 50)` doesn't say what 50 is. *(Assumed (headless))*
- **D8 — Cap at whole groups, cutting a group only when the first group alone is too long.** Chosen over a plain cut at `n` characters, because that leaves half groups such as `"introduc"` or a trailing hyphen; over cutting at the Title's Words, because Words don't line up with groups (`"rock&roll"` is one Word but two groups); and over raising `ValueError` or going over the limit when the first group is too long, because the Caller asked for at most `n` characters and a Slug is never empty. *(Assumed (headless))*

## Implementation

**Components used:** none

- **API:** `slugify(title: str, *, max_length: int | None = None) -> str` in `textkit/__init__.py`, with type hints and a docstring, next to `word_count`. Standard library only (`unicodedata`, `re`).
- **Flow:** if `max_length` is not `None` and below 1, raise `ValueError`; remove `'` and `’`; apply Unicode NFKD to the Title and encode it to ASCII, ignoring what doesn't fit (this splits `é` into `e` plus an accent mark and drops the mark); lower-case; replace each run of characters outside `a-z0-9` with one hyphen; strip hyphens from both ends; raise `ValueError` if the result is empty, with the original `title` (not the folded one) in its message.
- **Cap:** if `max_length` is set and the Slug is longer, take its first `max_length + 1` characters. If that has a hyphen, keep everything before the last hyphen; if not, keep the first `max_length` characters (AC6). Looking one character past the limit means a group that ends exactly at the limit is kept whole.
- **Risks:** letters such as `ß`, `ø` and `ł` have no NFKD decomposition, so they are left out (`"Straße"` gives `"strae"`, `"Ørsted"` gives `"rsted"`). This follows D1 and AC2; a Caller who needs these letters spelled out needs a later change.
- **README:** `README.md` names `slugify` with a one-line example, and a second example with `max_length`, as the constitution's definition of done requires.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC6 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC7 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
