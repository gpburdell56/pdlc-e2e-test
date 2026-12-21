# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A **Caller** gives `textkit` a **Title** and gets back its **Slug**, ready to use in a URL. A **Title** with no letters or digits has no **Slug**, so `textkit` raises an error instead.

## Goals
- A **Caller** can turn any **Title** that has a letter or digit into a **Slug** with one call.
- The same **Title** always gives the same **Slug**, however its accents are written.
- Letters from any script stay in the **Slug**, with the accents and vowel signs written on them.
- A **Title** with no letters or digits fails loudly, so the **Caller** never builds a URL with an empty part.

## Non-goals
- Limiting the length of a **Slug**.
- Making a **Slug** unique among others the **Caller** already has.
- Spelling letters outside ASCII with ASCII letters (for example, `é` as `e`).
- Choosing a separator other than a hyphen.

## User journey
1. **Caller** passes a **Title** that has at least one letter or digit to `slugify`. → AC1
2. **Caller** gets back the **Slug**: the letters and digits, in lower case where the script has cases, with one hyphen between each group of them. → AC1
3. **Caller** passes a **Title** with letters outside ASCII and gets them back in the **Slug**, with the marks written on them. → AC2

**Alternatives and failures**
- When the **Title** has no letters or digits, including an empty **Title**, `slugify` raises `ValueError`. → AC3

## Requirements & acceptance criteria

### AC1 — Slug from a Title
- **Given** a **Title** with at least one letter or digit
- **When** the **Caller** calls `slugify` with it
- **Then** it returns the **Title**'s groups of letters and digits, in their order and in lower case, with each run of other characters between them replaced by one hyphen, and no hyphen at the start or end

### AC2 — Letters outside ASCII are kept
- **Given** a **Title** with letters or digits outside ASCII, such as `Café`, `हिंदी` or `日本`
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** keeps those letters and digits, in lower case where the script has cases, and drops none of them
- **And** a combining mark, such as an accent or a vowel sign, that follows a letter or digit stays with it in the same group, and is not a place to put a hyphen
- **And** a letter written as a base letter plus a combining accent gives the same **Slug** as the same letter written as one character

### AC3 — A Title with no letters or digits is rejected
- **Given** a **Title** with no letters or digits, such as an empty **Title** or one of only spaces, punctuation or combining marks
- **When** the **Caller** calls `slugify` with it
- **Then** it raises `ValueError`

## Decisions
- **D1 — One hyphen between groups, none at the ends.** Chosen over one hyphen for each other character, or underscores, because it is the usual URL style and gives the same **Slug** however much space or punctuation a **Title** has.
- **D2 — Keep letters and digits from every script.** Chosen over spelling them in ASCII or dropping them, because a **Title** in a script without ASCII letters would then have no **Slug** even though it has letters.
- **D3 — Raise `ValueError` for a Title with no letters or digits.** Chosen over returning an empty string or a fixed name such as `untitled`, because an empty part breaks the URL and a fixed name gives many **Title**s the same **Slug** without the **Caller** knowing.
- **D4 — Combining marks stay with the letter or digit before them.** Chosen over counting only the characters for which `str.isalnum()` is true, because that splits a **Title** in scripts such as Devanagari at every vowel sign and drops the signs. A mark that follows no letter or digit is treated like punctuation.
- **D5 — Normalise the Title to NFC.** Chosen over NFKC, which changes what the **Title** says (`²` becomes `2`, `ﬁ` becomes `fi`), and over no normalisation, which gives two **Slug**s for **Title**s that look the same.

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`, with a docstring that says it returns the **Slug** and raises `ValueError`. It is pure and uses only the standard library (`unicodedata`).

- Lower-case `title` with `str.lower()`, then normalise it to NFC with `unicodedata.normalize`. One pass after lower case is enough: it also covers the base letter and combining mark that lower case can produce (`"İ".lower()` is `i` plus U+0307), and no character gives a different result with a second pass before lower case.
- Walk the characters. A character for which `str.isalnum()` is true starts or extends a group. A combining mark (`unicodedata.category(c)` starts with `M`) extends the group it follows, and is treated like any other character when no group is open. Every other character closes the open group.
- Join the groups with `-`. If there are none, raise `ValueError` with a message saying the **Title** has no letters or digits.
- Risk: `str.isalnum()` counts some characters as digits that a reader may not expect, such as `²`; they stay in the **Slug** (D5).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
