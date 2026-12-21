# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A Caller passes a Title to `textkit` and gets back its Slug, to use in a URL. A Slug is at most 50 characters long, and a long Title loses its last Groups whole rather than having one cut in half. A Title with no letters or digits has no Slug, and the Caller gets an error instead.

## Goals
- A Caller can turn any Title into a Slug with one function call.
- The same Title always gives the same Slug.
- A Slug is short enough for a URL, and stays readable: it ends at the end of a Group.
- A Caller learns at once when a Title cannot give a Slug, instead of getting an empty string.

## Non-goals
- Letting the Caller choose a different length limit.
- Turning letters from other scripts into ASCII letters (such as "é" into "e").
- Making Slugs unique across many Titles.

## User journey
1. **Caller** passes in a Title, a string with at least one letter or digit, by calling `slugify`, and gets back that Title's Slug, also a string. → AC1

**Alternatives and failures**
- When the Title would give a Slug longer than 50 characters, the **Caller** gets a Slug of at most 50 characters that keeps only its leading whole Groups, or, if its first Group alone is longer than 50 characters, the start of that Group. → AC3
- When the Title has no letters or digits (it is empty, or only spaces and punctuation), the **Caller** gets a `ValueError` whose message starts with "No Slug for this Title:". → AC2

## Requirements & acceptance criteria

### AC1 — Title becomes a Slug
- **Given** a Title that has at least one letter or digit, in any script
- **When** the Caller calls `slugify` with it
- **Then** the Caller gets back the Title's Groups, as [Title groups](../components/title-groups.md) gives them, each in lowercase, joined by single hyphens, shortened as AC3 says when that is longer than 50 characters

### AC2 — Title with no letters or digits is rejected
- **Given** a Title that has no letters or digits
- **When** the Caller calls `slugify` with it
- **Then** `slugify` raises `ValueError` with a message that starts with "No Slug for this Title:"

### AC3 — Long Slug is shortened at a Group boundary
- **Given** a Title whose Groups, joined by hyphens as AC1 describes, are longer than 50 characters
- **When** the Caller calls `slugify` with it
- **Then** the Caller gets back the most leading whole Groups that, joined by hyphens, are at most 50 characters long; if the first Group alone is longer than 50 characters, the Caller gets back the longest start of that Group that is at most 50 characters long and does not separate a letter or digit from its accent marks

## Decisions
- **D1 — A Slug is built from the Title's Groups.** Chosen over separate rules for Slugs, because File names handle accents and symbols the same way, and [Title groups](../components/title-groups.md) keeps the rule in one place. Title groups keeps letters from any script (its D1), so a Caller may need to percent-encode a Slug with non-ASCII letters before putting it in a URL.
- **D2 — A Title with no letters or digits raises `ValueError`.** Chosen over returning an empty string or a placeholder such as `untitled`, because an empty Slug makes a broken URL and a placeholder hides the Caller's mistake.
- **D3 — Hyphen as the only separator.** Chosen over underscores or keeping spaces, because hyphens are the common choice in URLs and need no escaping.
- **D4 — Each Group is lowercased after it is split off.** Title groups keeps case (its D3), so `slugify` lowers each Group itself; a letter that lowercases to a letter and an accent mark, such as "İ", keeps the mark in its Group.
- **D5 — A Slug is at most 50 characters, cut only between Groups.** The limit is fixed and counts characters as Python's `len()` does, so an accent mark counts as one. A long Slug keeps its leading whole Groups. Chosen over cutting at exactly 50 characters, which leaves half a Group, and over a limit the Caller sets, which nothing needs yet. When the first Group alone is longer than 50 characters, it is cut, keeping each letter or digit with its accent marks. Chosen over raising `ValueError`, which would reject a valid Title, and over returning the whole Group, which would break the limit.

## Implementation

**Components used:** [Title groups](../components/title-groups.md)

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`, with type hints and a docstring. It is pure: no I/O, and it does not change its argument.

A combining mark is a character whose `unicodedata.category` starts with `M`. `slugify` takes the runs from `_title_groups(title)` and lowercases each with `str.lower()`. If there are no runs, it raises `ValueError` with the message `No Slug for this Title: it has no letters or digits`. Otherwise it joins the runs with `-`, adding runs from the start while the result stays within 50 characters, the module constant `MAX_SLUG_LENGTH`. If even the first run is longer than that, it keeps the first 50 characters of that run, then drops characters from the end while the next character of the run is a combining mark, so no letter or digit loses its marks. It does not check that the argument is a `str`; the type hint says so.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
