# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
A Caller turns a Title into a Slug with one call, `slugify`, and gets the same Slug for the same Title every time. A Slug is never longer than 50 characters: a longer one is cut back to the whole Runs that fit. A Title with no letters or digits fails loudly with `ValueError` instead of giving an empty Slug.

## Goals
- Callers get one consistent Slug for a Title, without writing their own code.
- Callers get a Slug short enough for a tidy URL, file name or anchor, without trimming it themselves.
- A Title that can't make a Slug always raises an error. It never returns an empty Slug.

## Non-goals
- Making Slugs unique across Titles, such as by adding a number suffix. textkit functions keep no shared state, so two long Titles that start the same way can give the same Slug.
- Letting the Caller choose the length limit.
- Turning non-ASCII letters into ASCII, such as `"é"` into `"e"`.

## User journey
1. **Caller** calls `slugify` with one Title, as a string, and gets back one Slug, as a string. → AC1
2. **Caller** gets back the Slug: the Title's Runs, lowercased, joined by single hyphens, and at most 50 characters long. → AC1, AC2, AC3
3. **Caller** uses the Slug in a URL, file name or anchor. → AC1

**Alternatives and failures**
- The Title has letters outside ASCII, such as `"Café"` or `"日本"`: the Slug keeps them. → AC2
- The Title is long: the Slug keeps the leading Runs that fit in 50 characters and ends at the end of a Run. → AC3
- The Title's first Run alone is longer than 50 characters: the Slug is its first 50 characters. → AC3
- The Title has no letters or digits, such as `""` or `"!!!"`: `slugify` raises `ValueError` whose message shows the Title, and the Caller falls back to something else, such as an id. → AC4

## Requirements & acceptance criteria

### AC1 — Title becomes a Slug
- **Given** a Title that contains at least one letter or digit, whose Runs, lowercased and joined by single hyphens, make at most 50 characters as counted in AC3
- **When** the Caller calls `slugify` with it
- **Then** it returns the Title's Runs, lowercased, in order, joined by single hyphens, with no hyphen at the start or end; every other character, including whitespace, apostrophes and underscores, only separates Runs

### AC2 — Letters outside ASCII are kept
- **Given** a Title with letters or digits outside ASCII
- **When** the Caller calls `slugify` with it
- **Then** the Slug keeps those letters and digits, lowercased, and is the same whether an accented letter that Unicode also has as one character is written as that character or as a letter followed by a combining accent

### AC3 — A long Slug is cut back to whole Runs
- **Given** a Title whose Runs, lowercased and joined by single hyphens as in AC1, make more than 50 characters
- **When** the Caller calls `slugify` with it
- **Then** it returns the longest sequence of those Runs, from the first, joined by single hyphens, that is at most 50 characters long, with no hyphen at the end; if the first Run alone is longer than 50 characters, it returns that Run's first 50 characters. Length is counted in characters after NFC normalization, so each letter outside ASCII counts as one

### AC4 — A Title with no letters or digits is rejected
- **Given** a Title with no letters or digits, including an empty Title or one made only of whitespace or punctuation
- **When** the Caller calls `slugify` with it
- **Then** it raises `ValueError`. The message says the Title has no letters or digits and shows the Title exactly as the Caller passed it, in quotes, as Python's `repr` writes it, so an empty or whitespace-only Title is visible (`''`, `'   '`)

## Decisions
- **D1 — Keep letters and digits from every script, lowercased.** Chosen over turning them into ASCII (`"Café"` → `"cafe"`) or dropping non-ASCII characters, because those make `"日本"` give an empty Slug; this way, "has letters or digits" always means "gives a Slug".
- **D2 — Every character that isn't a letter or digit is a separator, apostrophes included** (`"Don't Panic"` → `"don-t-panic"`). Chosen over deleting apostrophes without a separator, because one rule for all punctuation is simpler to predict.
- **D3 — A Slug is at most 50 characters, a fixed limit with no parameter.** Chosen over no limit, which leaves each Caller to trim Slugs in its own way, and over an optional `max_length` parameter, because no Caller needs another limit and one fixed rule gives one Slug per Title. Length is counted in characters (`len`), not UTF-8 bytes or percent-encoded length, because that is what a reader sees.
- **D4 — Reject a Title with no letters or digits with `ValueError`.** Chosen over returning an empty string or a placeholder such as `"untitled"`, because both quietly give broken or colliding URLs; the Caller decides what to fall back to.
- **D5 — Normalize the Title to Unicode NFC before reading it.** Chosen over reading it as given, because a combining accent is not a letter, so `"Cafe\u0301"` would give `"cafe"` while `"Café"` gives `"café"`, two Slugs for one visible Title.
- **D6 — A letter or digit is a character for which `str.isalnum()` is true.** Chosen over a regular expression such as `[a-z0-9]` or matching Unicode categories by hand, because it follows D1 with the standard library alone.
- **D7 — Shorten by dropping whole Runs from the end; cut the first Run hard only when it alone is over 50.** Chosen over a plain cut at 50, which splits a Run or leaves a trailing hyphen, and, for an over-long first Run, over keeping it whole or raising `ValueError`, because "at most 50" must always hold and shortening must never make a Slug empty.

## Implementation

**Components used:** none

- `textkit/slugs.py` holds `slugify(title: str) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `word_count`.
- Flow: normalize the Title with `unicodedata.normalize("NFC", title)` (D5), lowercase it with `str.lower()`, split it into Runs of characters for which `str.isalnum()` is true (D6). If there are no Runs, raise `ValueError(f"title has no letters or digits: {title!r}")` (D4), using the Title as passed in, before normalizing or lowercasing. Otherwise add Runs from the first, with a `"-"` between them, while the result stays within 50 characters (D3, D7). If not even the first Run fits, return its first 50 characters.
- The limit is a private module constant, `_MAX_LENGTH = 50`. It is not exported: the constitution exports functions, and no Caller needs to read it.
- Standard library only (`unicodedata`); no state, no I/O.
- No check for non-`str` input: the type hint says what `slugify` takes, and the coding rules say not to re-check it.
- Risk: lowercasing a few letters adds a combining mark (`"İ".lower()` is `"i"` plus a combining dot). The mark is not a letter or digit, so it acts as a separator. This is rare and follows from D5 and D6; tests don't need to cover it.
- Risk: two long Titles that share their first 50 characters of Slug give the same Slug. This is accepted (see Non-goals).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC2 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC3 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC4 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
