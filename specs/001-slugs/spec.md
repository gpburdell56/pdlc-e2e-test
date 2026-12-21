# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A Caller passes a Title to `textkit` and gets back its Slug, to use in a URL. A Slug is at most 50 characters long, and a long Title loses its last groups whole rather than having one cut in half. A Title with no letters or digits has no Slug, and the Caller gets an error instead.

## Goals
- A Caller can turn any Title into a Slug with one function call.
- The same Title always gives the same Slug.
- A Slug is short enough for a URL, and stays readable: it ends at the end of a group.
- A Caller learns at once when a Title cannot give a Slug, instead of getting an empty string.

## Non-goals
- Letting the Caller choose a different length limit.
- Turning letters from other scripts into ASCII letters (such as "é" into "e").
- Making Slugs unique across many Titles.

## User journey
1. **Caller** passes in a Title, a string with at least one letter or digit, by calling `slugify`, and gets back that Title's Slug, also a string. → AC1

**Alternatives and failures**
- When the Title would give a Slug longer than 50 characters, the **Caller** gets a Slug of at most 50 characters that keeps only its leading whole groups, or, if its first group alone is longer than 50 characters, the start of that group. → AC3
- When the Title has no letters or digits (it is empty, or only spaces and punctuation), the **Caller** gets a `ValueError` whose message starts with "No Slug for this Title:". → AC2

## Requirements & acceptance criteria

### AC1 — Title becomes a Slug
- **Given** a Title that has at least one letter or digit, in any script
- **When** the Caller calls `slugify` with it
- **Then** the Caller gets back the Title's letters and digits in lowercase, in their order, each with any accent marks on it, with each run of other characters between them replaced by one hyphen, and no hyphen at the start or end, shortened as AC3 says when that is longer than 50 characters

### AC2 — Title with no letters or digits is rejected
- **Given** a Title that has no letters or digits
- **When** the Caller calls `slugify` with it
- **Then** `slugify` raises `ValueError` with a message that starts with "No Slug for this Title:"

### AC3 — Long Slug is shortened at a group boundary
- **Given** a Title whose groups, joined by hyphens as AC1 describes, are longer than 50 characters
- **When** the Caller calls `slugify` with it
- **Then** the Caller gets back the most leading whole groups that, joined by hyphens, are at most 50 characters long; if the first group alone is longer than 50 characters, the Caller gets back the longest start of that group that is at most 50 characters long and does not separate a letter or digit from its accent marks

## Decisions
- **D1 — Letters and digits from any script are kept.** Chosen over keeping ASCII letters and digits only, or turning accented letters into ASCII, because it matches the error rule exactly (a Title with letters always gives a Slug) and loses nothing from non-English Titles. A Caller may need to percent-encode a Slug with non-ASCII letters before putting it in a URL.
- **D2 — A Title with no letters or digits raises `ValueError`.** Chosen over returning an empty string or a placeholder such as `untitled`, because an empty Slug makes a broken URL and a placeholder hides the Caller's mistake.
- **D3 — Hyphen as the only separator.** Chosen over underscores or keeping spaces, because hyphens are the common choice in URLs and need no escaping.
- **D4 — Accent marks stay with their letter.** `slugify` puts the Title in NFC form (Unicode's composed form) first, and keeps any combining accent mark as part of the letter or digit before it. Chosen over dropping the marks or treating them as separators, because "Café" and "İstanbul" must not split into "cafe-" or "i-stanbul", and the same Title typed in composed or decomposed form gives the same Slug.
- **D5 — A Slug is at most 50 characters, cut only between groups.** The limit is fixed and counts characters as Python's `len()` does, so an accent mark counts as one. A long Slug keeps its leading whole groups. Chosen over cutting at exactly 50 characters, which leaves half a group, and over a limit the Caller sets, which nothing needs yet. When the first group alone is longer than 50 characters, it is cut, keeping each letter or digit with its accent marks (D4). Chosen over raising `ValueError`, which would reject a valid Title, and over returning the whole group, which would break the limit.

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`, with type hints and a docstring. It is pure: no I/O, and it does not change its argument.

A letter or digit is a character for which `str.isalnum()` is true; a combining mark is one whose `unicodedata.category` starts with `M`. `slugify` puts the Title in NFC form with `unicodedata.normalize`, lowercases it with `str.lower()`, then splits it into runs of letters and digits. A combining mark belongs to a run when the character before it is a letter, digit or mark already in that run; any other combining mark separates runs, like any other character. Lowercasing comes after NFC, so a letter that lowercases to a letter and a combining mark, such as `İ` to `i` and U+0307, keeps the mark in its run. If there are no runs, it raises `ValueError` with the message `No Slug for this Title: it has no letters or digits`. Otherwise it joins the runs with `-`, adding runs from the start while the result stays within 50 characters, the module constant `MAX_SLUG_LENGTH`. If even the first run is longer than that, it keeps the first 50 characters of that run, then drops characters from the end while the next character of the run is a combining mark, so no letter or digit loses its marks. It does not check that the argument is a `str`; the type hint says so.

Risk: `str.isalnum()` is true for some characters that are not plain letters or digits, such as `²`. They are kept, as D1 allows.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
