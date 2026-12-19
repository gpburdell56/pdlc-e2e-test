# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
A Caller turns a Title into a Slug with one call, `slugify`, and gets the same Slug for the same Title every time. A Title with no letters or digits fails loudly with `ValueError` instead of giving an empty Slug.

## Goals
- Callers get one consistent Slug for a Title, without writing their own code.
- A Title that can't make a Slug always raises an error. It never returns an empty Slug.

## Non-goals
- Making Slugs unique across Titles, such as by adding a number suffix. textkit functions keep no shared state.
- Limiting the length of a Slug. Callers trim it themselves if they need to.
- Turning non-ASCII letters into ASCII, such as `"é"` into `"e"`.

## User journey
1. **Caller** passes a Title to `slugify`. → AC1
2. **Caller** gets back the Slug: the Title's letters and digits, lowercased, with each group of other characters replaced by one hyphen. → AC1, AC2, AC3
3. **Caller** uses the Slug in a URL, file name or anchor. → AC1

**Alternatives and failures**
- The Title has letters outside ASCII, such as `"Café"` or `"日本"`: the Slug keeps them. → AC2
- The Title is very long: the Slug keeps every letter and digit. → AC3
- The Title has no letters or digits, such as `""` or `"!!!"`: `slugify` raises `ValueError`, and the Caller falls back to something else, such as an id. → AC4

## Requirements & acceptance criteria

### AC1 — Title becomes a Slug
- **Given** a Title that contains at least one letter or digit
- **When** the Caller calls `slugify` with it
- **Then** it returns the Title's runs of letters and digits, lowercased, in order, joined by single hyphens, with no hyphen at the start or end; every other character, including whitespace, apostrophes and underscores, only separates runs

### AC2 — Letters outside ASCII are kept
- **Given** a Title with letters or digits outside ASCII
- **When** the Caller calls `slugify` with it
- **Then** the Slug keeps those letters and digits, lowercased, and is the same whether an accented letter that Unicode also has as one character is written as that character or as a letter followed by a combining accent

### AC3 — No length limit
- **Given** a Title of any length
- **When** the Caller calls `slugify` with it
- **Then** the Slug contains every letter and digit of the Title; nothing is cut off

### AC4 — A Title with no letters or digits is rejected
- **Given** a Title with no letters or digits, including an empty Title or one made only of whitespace or punctuation
- **When** the Caller calls `slugify` with it
- **Then** it raises `ValueError` with a message saying the Title has no letters or digits

## Decisions
- **D1 — Keep letters and digits from every script, lowercased.** Chosen over turning them into ASCII (`"Café"` → `"cafe"`) or dropping non-ASCII characters, because those make `"日本"` give an empty Slug; this way, "has letters or digits" always means "gives a Slug".
- **D2 — Every character that isn't a letter or digit is a separator, apostrophes included** (`"Don't Panic"` → `"don-t-panic"`). Chosen over deleting apostrophes without a separator, because one rule for all punctuation is simpler to predict.
- **D3 — No length limit.** Chosen over a fixed maximum or an optional parameter, because a limit that fits every Caller doesn't exist, and Callers can trim a Slug themselves.
- **D4 — Reject a Title with no letters or digits with `ValueError`.** Chosen over returning an empty string or a placeholder such as `"untitled"`, because both quietly give broken or colliding URLs; the Caller decides what to fall back to.
- **D5 — Normalize the Title to Unicode NFC before reading it.** Chosen over reading it as given, because a combining accent is not a letter, so `"Cafe\u0301"` would give `"cafe"` while `"Café"` gives `"café"`, two Slugs for one visible Title.
- **D6 — A letter or digit is a character for which `str.isalnum()` is true.** Chosen over a regular expression such as `[a-z0-9]` or matching Unicode categories by hand, because it follows D1 with the standard library alone.

## Implementation

**Components used:** none

- `textkit/slugs.py` holds `slugify(title: str) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `word_count`.
- Flow: normalize the Title with `unicodedata.normalize("NFC", title)` (D5), lowercase it with `str.lower()`, split it into runs of characters for which `str.isalnum()` is true (D6), and join the runs with `"-"`. If there are no runs, raise `ValueError("title has no letters or digits")` (D4).
- Standard library only (`unicodedata`); no state, no I/O.
- No check for non-`str` input: the type hint says what `slugify` takes, and the coding rules say not to re-check it.
- Risk: lowercasing a few letters adds a combining mark (`"İ".lower()` is `"i"` plus a combining dot). The mark is not a letter or digit, so it acts as a separator. This is rare and follows from D5 and D6; tests don't need to cover it.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC2 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC3 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
| AC4 | `tests/test_slugs.py` | `textkit/slugs.py` `slugify` |
