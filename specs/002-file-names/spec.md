# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version.

## Summary
A **Caller** gives `textkit` a **Title**, the **Existing name**s in a folder and, if it wants one, an extension, and gets back a **File name** that differs from every **Existing name**. The **File name** keeps the **Title**'s letters, digits and marks as a **Slug** does, in the **Title**'s own letter case, with underscores between them. A **Title** with no letters or digits has no **File name**, so `textkit` raises an error instead.

## Goals
- A **Caller** can turn any **Title** that has a letter or digit into a **File name** with one call.
- A **File name** has only letters, digits, their marks and underscores before its extension, so no character before its extension has a special meaning in a path.
- A **File name** keeps the **Title**'s letter case, so it reads like the **Title**.
- A **File name** never matches an **Existing name**, even one that differs only in letter case or in how its accents are written.
- A **Title** with no letters or digits fails loudly, so the **Caller** never makes a file with an empty name.

## Non-goals
- Reading the folder: the **Caller** lists it and passes the **Existing name**s, so the function stays pure.
- Checking or cleaning the extension the **Caller** passes.
- Avoiding names that some systems reserve, such as `CON` or `NUL` on Windows.
- Spelling letters outside ASCII with ASCII letters (for example, `é` as `e`).
- Making a **File name** unique against files made after the call.

## User journey
1. **Caller** lists the names of the files in a folder, and calls `file_name` with a **Title** that has at least one letter or digit and those **Existing name**s. → AC1
2. **Caller** gets back the **File name**: the **Title**'s groups of letters and digits in its own letter case, with one underscore between each group, at most 50 characters long. → AC1, AC2
3. **Caller** passes an extension, such as `.md`, and gets it back at the end of the **File name**. → AC4
4. **Caller** passes a **Title** whose **File name** is already an **Existing name**, and gets back the **File name** with the lowest number from 2 up that makes it differ from every **Existing name**, ready to make the file with. → AC5

**Alternatives and failures**
- When the **Title** has no letters or digits, including an empty **Title**, `file_name` raises `ValueError` with a message that starts with `No File name for this Title:`. → AC3

## Requirements & acceptance criteria

### AC1 — File name from a Title
- **Given** a **Title** with at least one letter or digit, whose groups of letters and digits joined by underscores are at most 50 characters long, no **Existing name**s and no extension
- **When** the **Caller** calls `file_name` with it
- **Then** it returns the **Title**'s groups of letters and digits, as the **Title groups** component gives them (G1), in the **Title**'s own letter case
- **And** the groups are joined by underscores as the **Title groups** component joins them (G2)

### AC2 — A long File name is cut as a Slug is
- **Given** a **Title** whose groups joined by underscores are longer than 50 characters
- **When** the **Caller** calls `file_name` with it
- **Then** the part of the **File name** made from the **Title** is cut to at most 50 characters as the **Title groups** component cuts it (G2, G3)

### AC3 — A Title with no letters or digits is rejected
- **Given** a **Title** with no letters or digits, such as an empty **Title** or one of only spaces, punctuation or combining marks
- **When** the **Caller** calls `file_name` with it
- **Then** it raises `ValueError`
- **And** the error message starts with `No File name for this Title:`

### AC4 — The extension goes at the end
- **Given** a **Title** with at least one letter or digit and an extension, such as `.md`
- **When** the **Caller** calls `file_name` with them
- **Then** the **File name** ends with the extension exactly as the **Caller** passed it

### AC5 — A File name differs from every Existing name
- **Given** a **Title** and **Existing name**s, one of which matches the **File name** the **Title** would give
- **When** the **Caller** calls `file_name` with them
- **Then** it puts an underscore and the lowest whole number from 2 up after the part made from the **Title**, before the extension, so that the **File name** matches no **Existing name**
- **And** two names match when they are the same after ignoring letter case and how accents are written

## Decisions
- **D1 — The Caller passes the Existing names.** Chosen over reading the folder inside `file_name`, because public functions in `textkit` are pure and do no file input or output.
- **D2 — Keep the Title's letter case and join groups with underscores.** Chosen over lower case and hyphens as in a **Slug**, because a **File name** should read like the **Title**, and a shell or a double-click selects a name joined by underscores whole, where it often stops at a hyphen.
- **D3 — Use the same groups and the same 50-character cut as a Slug.** Chosen over keeping every character a file system allows, or cutting at the system's limit of 255 bytes, because one rule for accents and symbols gives the same result in both, and 50 characters keeps the **File name** far below every system's limit.
- **D4 — Match Existing names ignoring letter case and how accents are written.** Chosen over an exact match, because folders on macOS and Windows treat `Report.md` and `report.md` as the same file, and macOS may store `é` as `e` plus an accent.
- **D5 — Add `_2`, `_3`… before the extension.** Chosen over ` (2)`, which brings back a space and brackets, and over counting from 1, because the first file keeps the plain name and the second is the second.
- **D6 — Add the number after the 50-character cut.** Chosen over cutting the **Title**'s part shorter to make room, because the part made from the **Title** then stays the same in every **File name** made from it.
- **D7 — Raise `ValueError` for a Title with no letters or digits.** Chosen over a fixed name such as `untitled`, for the same reason as a **Slug**: a fixed name hides from the **Caller** that the **Title** gave nothing.

## Implementation

**Components used:** [Title groups](../components/title-groups.md)

`file_name(title: str, existing: Iterable[str] = (), extension: str = "") -> str` lives in `textkit/__init__.py`, next to `slugify`, with a docstring that says it returns the **File name**, that it differs from every name in `existing`, and that it raises `ValueError`. It is pure and uses only the standard library (`unicodedata`, `collections.abc.Iterable`).

- Call `_title_groups(title)` without changing case. If it returns no groups, raise `ValueError` with a message that starts with `No File name for this Title:` and goes on to say the **Title** has no letters or digits.
- Call `_join_within(groups, "_")` to get the base.
- Build a set of keys from `existing`, with the key of a name, from the private helper `_match_key`, being `unicodedata.normalize("NFD", unicodedata.normalize("NFD", name).casefold())`, the usual way to compare two strings ignoring case and how accents are written.
- Try `base + extension`, then `base + "_2" + extension`, `base + "_3" + extension` and so on, and return the first whose key is not in the set.
- Risk: an extension that holds a path separator or other unsafe characters is passed through (Non-goals).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC2 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC3 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC4 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
| AC5 | `tests/test_file_name.py` | `textkit/__init__.py` `file_name` |
