# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A Caller passes a document's Title and the names of the files already in a folder to `textkit`, and gets back a File name for the document. The File name keeps the Title's case, joins its Groups with underscores, and matches none of the names already there. A Title with no letters or digits has no File name, and the Caller gets an error instead.

## Goals
- A Caller can turn any Title into a File name with one function call.
- A File name uses only the Title's letters, digits and accent marks, plus underscores, so it is safe in a folder.
- A Title's accents and symbols are handled the same way as in its Slug.
- A File name never matches a file already in the folder, even on a folder that ignores case.
- A Caller learns at once when a Title cannot give a File name, instead of getting an empty string.

## Non-goals
- Reading the folder: the Caller passes in the names already in it.
- Adding or recognising file extensions such as `.txt`.
- Limiting the length of a File name.
- Avoiding names a system reserves, such as `CON` on Windows.

## User journey
1. **Caller** passes in a Title with at least one letter or digit, and the names of the files already in the folder, by calling `file_name`, and gets back that Title's Groups joined by underscores. → AC1

**Alternatives and failures**
- When that name matches a name already in the folder, the **Caller** gets it with `_2`, `_3` or the next free number added. → AC3
- When the Title has no letters or digits (it is empty, or only spaces and punctuation), the **Caller** gets a `ValueError` whose message starts with "No File name for this Title:". → AC2

## Requirements & acceptance criteria

### AC1 — Title becomes a File name
- **Given** a Title with at least one letter or digit, and names already in the folder that do not match the result as AC3 says
- **When** the Caller calls `file_name` with them
- **Then** the Caller gets back the Title's Groups, as [Title groups](../components/title-groups.md) gives them, joined by single underscores

### AC2 — Title with no letters or digits is rejected
- **Given** a Title that has no letters or digits
- **When** the Caller calls `file_name` with it
- **Then** `file_name` raises `ValueError` with a message that starts with "No File name for this Title:"

### AC3 — A taken name gets the smallest free number
- **Given** a Title whose name, as AC1 gives it, matches a name already in the folder, where two names match when they are equal after both are put in NFC form and their case is ignored
- **When** the Caller calls `file_name` with them
- **Then** the Caller gets back that name followed by `_` and the smallest whole number from 2 up for which the result matches no name already in the folder

## Decisions
- **D1 — Groups come from Title groups, the same as for a Slug.** Chosen over separate rules for File names, because the Caller asked for accents and symbols to be handled the same way in both, and one rule cannot drift into two.
- **D2 — Underscore as the only separator, and the Title's case kept.** Chosen over hyphens or lowercase, which is what a Slug does, because a File name is read by people in a folder, where case helps, and underscores keep it one word for shells and scripts.
- **D3 — A Title with no letters or digits raises `ValueError`.** Chosen over returning a placeholder such as `untitled`, because a placeholder hides the Caller's mistake, the same reason as for Slugs.
- **D4 — Names match when they differ only in case or in composed or decomposed accents.** Chosen over exact matching, because folders on macOS and Windows treat such names as the same file, and macOS may store accents decomposed.
- **D5 — A taken name gets `_2`, `_3` and so on.** Chosen over `(1)`, a hyphen or a random suffix, because the suffix then uses only digits and an underscore, so the name stays safe, and the first copy reads as the second document.
- **D6 — The Caller passes in the names in the folder, without extensions.** Chosen over reading the folder, because `textkit` functions do no I/O (constitution). Names are compared whole, so a Caller that adds an extension passes the names without theirs.

## Implementation

**Components used:** [Title groups](../components/title-groups.md)

`file_name(title: str, existing: Collection[str]) -> str` lives in `textkit/__init__.py`, next to `slugify`, with type hints and a docstring. It is pure: no I/O, and it does not change its arguments.

It takes the Groups from `_title_groups(title)`. If there are none, it raises `ValueError` with the message `No File name for this Title: it has no letters or digits`. Otherwise it joins them with `_`. It builds a set of the existing names, each put through the private helper `_match_key`, which applies `unicodedata.normalize("NFC", ...)` and then `str.casefold()`, and compares candidates the same way: first the joined name, then the name with `_2`, `_3`, … added, returning the first that is not in the set. It does not check argument types; the type hints say so.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC2 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC3 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
