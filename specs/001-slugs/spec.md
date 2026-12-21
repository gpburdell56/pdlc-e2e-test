# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A **Caller** gives `textkit` a **Title** and gets back its **Slug**, ready to use in a URL. A **Slug** is at most 50 characters long: a long **Title** gives a **Slug** cut at a hyphen, unless its first group of letters and digits alone is longer than 50 characters. A **Title** with no letters or digits has no **Slug**, so `textkit` raises an error instead.

## Goals
- A **Caller** can turn any **Title** that has a letter or digit into a **Slug** with one call.
- The same **Title** always gives the same **Slug**, however its accents are written.
- Letters from any script stay in the **Slug**, with the accents and vowel signs written on them.
- A **Slug** is never longer than 50 characters, so it fits in a URL however long the **Title** is.
- A **Slug** cut to 50 characters ends with whole groups of letters and digits when its first group fits. A cut never parts a letter from its marks unless that letter and its marks alone are longer than 50 characters.
- A **Title** with no letters or digits fails loudly, so the **Caller** never builds a URL with an empty part.

## Non-goals
- Letting the **Caller** choose a length limit other than 50 characters.
- Making a **Slug** unique among others the **Caller** already has.
- Spelling letters outside ASCII with ASCII letters (for example, `é` as `e`).
- Choosing a separator other than a hyphen.

## User journey
1. **Caller** calls `slugify` with one string, a **Title** that has at least one letter or digit, and gets back one string, the **Slug** of that **Title**. → AC1
2. **Caller** gets back the **Slug**: the letters and digits, in lower case where the script has cases, with one hyphen between each group of them. → AC1
3. **Caller** passes a **Title** with letters outside ASCII and gets them back in the **Slug**, with the marks written on them. → AC2
4. **Caller** passes a long **Title** and gets back a **Slug** of at most 50 characters that ends with a whole group. → AC4

**Alternatives and failures**
- When the **Title** has no letters or digits, including an empty **Title**, `slugify` raises `ValueError` with a message that starts with `No Slug for this Title:`. → AC3
- When the first group of letters and digits alone is longer than 50 characters, the **Slug** is the start of that group. → AC5

## Requirements & acceptance criteria

### AC1 — Slug from a Title
- **Given** a **Title** with at least one letter or digit, whose groups of letters and digits joined by hyphens are at most 50 characters long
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
- **And** the error message starts with `No Slug for this Title:`

### AC4 — A long Slug is cut at a hyphen
- **Given** a **Title** whose groups of letters and digits, joined by hyphens as in AC1, are longer than 50 characters, and whose first group is at most 50 characters
- **When** the **Caller** calls `slugify` with it
- **Then** it returns the most groups from the start that fit in 50 characters, joined by hyphens, with no hyphen at the end

### AC5 — A first group longer than 50 characters is cut inside it
- **Given** a **Title** whose first group of letters and digits is longer than 50 characters
- **When** the **Caller** calls `slugify` with it
- **Then** it returns the longest start of that group that is at most 50 characters and does not part a letter or digit from the combining marks that follow it
- **And** if the first letter or digit and its marks are together longer than 50 characters, it returns the first 50 characters of the group

## Decisions
- **D1 — One hyphen between groups, none at the ends.** Chosen over one hyphen for each other character, or underscores, because it is the usual URL style and gives the same **Slug** however much space or punctuation a **Title** has.
- **D2 — Keep letters and digits from every script.** Chosen over spelling them in ASCII or dropping them, because a **Title** in a script without ASCII letters would then have no **Slug** even though it has letters.
- **D3 — Raise `ValueError` for a Title with no letters or digits.** Chosen over returning an empty string or a fixed name such as `untitled`, because an empty part breaks the URL and a fixed name gives many **Title**s the same **Slug** without the **Caller** knowing.
- **D4 — Combining marks stay with the letter or digit before them.** Chosen over counting only the characters for which `str.isalnum()` is true, because that splits a **Title** in scripts such as Devanagari at every vowel sign and drops the signs. A mark that follows no letter or digit is treated like punctuation.
- **D5 — Normalise the Title to NFC.** Chosen over NFKC, which changes what the **Title** says (`²` becomes `2`, `ﬁ` becomes `fi`), and over no normalisation, which gives two **Slug**s for **Title**s that look the same.
- **D6 — A fixed limit of 50 characters, counted as Python counts a string.** Chosen over a limit the **Caller** passes, because one limit is all that is asked for and keeps the call simple, and over counting UTF-8 bytes or what a reader sees as one letter, because the length of the string is what a **Caller** can check with `len`. A combining mark counts as one character.
- **D7 — Cut between groups of letters and digits when the first group fits.** Chosen over cutting at the 50th character, which leaves part of a group, and over cutting between whitespace-separated **Word**s, because a **Word** such as `don't` is two groups in the **Slug** and a cut between them is just as clean.
- **D8 — Cut inside a first group longer than 50 characters.** Chosen over returning the whole group, which breaks the limit, and over raising `ValueError`, which rejects a **Title** that has letters. The cut keeps each letter with its marks (D4) unless even the first letter does not fit with its marks, so the **Slug** is never empty.

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`, with a docstring that says it returns the **Slug**, that the **Slug** is at most 50 characters, and that it raises `ValueError`. It is pure and uses only the standard library (`unicodedata`).

- Lower-case `title` with `str.lower()`, then normalise it to NFC with `unicodedata.normalize`. One pass after lower case is enough: it also covers the base letter and combining mark that lower case can produce (`"İ".lower()` is `i` plus U+0307), and no character gives a different result with a second pass before lower case.
- Walk the characters. A character for which `str.isalnum()` is true starts or extends a group. A combining mark (`unicodedata.category(c)` starts with `M`) extends the group it follows, and is treated like any other character when no group is open. Every other character closes the open group.
- If there are no groups, raise `ValueError` with a message that starts with `No Slug for this Title:` and goes on to say the **Title** has no letters or digits.
- Keep the limit in a module constant, `_MAX_SLUG_LENGTH = 50`. Add groups from the start while the groups joined by `-` stay within it (AC4).
- If the first group alone is longer than the limit (AC5), set `cut` to 50. While the character at `cut` is a combining mark, step `cut` back by one; this drops the letter whose marks would be split. If `cut` reaches 0, set it back to 50. Return the group up to `cut`.
- Risk: `str.isalnum()` counts some characters as digits that a reader may not expect, such as `²`; they stay in the **Slug** (D5).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
