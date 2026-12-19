# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
A Caller turns a Title into a File name with one call, `file_name`, passing the Existing names of the target folder and, optionally, an extension. The File name keeps the Title's letter case, joins its Runs with underscores, and gets a number suffix such as `_2` when it would clash with an Existing name. A Title with no letters or digits, or an unsafe extension, fails loudly with `ValueError`.

## Goals
- Callers get one consistent, safe File name for a Title, without writing their own cleaning code.
- Callers never overwrite a file because two Titles, or two letter cases, give the same File name.
- A Title's accents and symbols are read exactly as for a Slug; only the letter case and the joiner differ.

## Non-goals
- Listing the folder: the Caller reads the Existing names itself, because textkit functions do no I/O.
- Avoiding names reserved on some systems, such as `CON` or `NUL` on Windows.
- Extensions with more than one dot, such as `.tar.gz`.
- Letting the Caller choose the length limit, the joiner or the suffix.

## User journey
1. **Caller** reads the Existing names from the target folder. → AC5
2. **Caller** calls `file_name` with the Title, the Existing names and, optionally, an extension such as `".md"`. → AC1, AC3
3. **Caller** gets back one File name: the Title's Runs in their original case, joined by single underscores, at most 50 characters before the extension. → AC1, AC2, AC3
4. **Caller** saves the file under that File name, knowing it matches no Existing name, ignoring case. → AC5

**Alternatives and failures**
- The Title is long: the File name keeps the leading Runs that fit. → AC2
- The File name clashes with an Existing name, even only in letter case: `file_name` adds `_2`, `_3`, … before the extension. → AC5
- The extension is not empty and not a dot followed by letters or digits, such as `"md"` or `"./x"`: `file_name` raises `ValueError` whose message shows the extension. → AC4
- The Title has no letters or digits, such as `""` or `"!!!"`: `file_name` raises `ValueError` whose message shows the Title, and the Caller falls back to something else. → AC6

## Requirements & acceptance criteria

### AC1 — Title becomes a File name
- **Given** a Title with at least one letter or digit, whose Runs joined by single underscores make at most 50 characters, no extension, and no Existing name that clashes as in AC5
- **When** the Caller calls `file_name` with it
- **Then** it returns the Title's Runs, read as in Run splitting G1 without lowercasing, in their original case and order, joined by single underscores, with no underscore at the start or end

### AC2 — A long File name is cut back to whole Runs
- **Given** a Title whose Runs, joined by single underscores and followed by any suffix from AC5, make more than 50 characters
- **When** the Caller calls `file_name` with it
- **Then** the part of the File name before any suffix and extension is those Runs fitted to 50 characters, minus the length of the suffix from AC5 if there is one, with `_` as the joiner, as Run splitting G2 describes. The part before the extension is never longer than 50 characters

### AC3 — The extension is added at the end
- **Given** a Title and an extension that AC4 accepts
- **When** the Caller calls `file_name` with them
- **Then** the File name ends with the extension exactly as given, after any suffix from AC5. The extension does not count toward the 50 characters in AC2. An empty extension, the default, adds nothing

### AC4 — An unsafe extension is rejected
- **Given** an extension that is not empty and is not a single `.` followed by one or more characters for which `str.isalnum()` is true
- **When** the Caller calls `file_name` with it
- **Then** it raises `ValueError`. The message says the extension is not valid and shows the extension as Python's `repr` writes it

### AC5 — The File name avoids the Existing names
- **Given** a Title, an extension and Existing names
- **When** the Caller calls `file_name` with them
- **Then** it returns the name from AC1–AC3 if no Existing name matches it. Otherwise it adds `_N` before the extension, with the smallest N of 2 or more that gives a name matching no Existing name. Two names match when they are equal after Unicode NFC normalization and `str.casefold()`

### AC6 — A Title with no letters or digits is rejected
- **Given** a Title with no letters or digits, including an empty Title or one made only of whitespace or punctuation
- **When** the Caller calls `file_name` with it
- **Then** it raises `ValueError`. The message says the Title has no letters or digits and shows the Title exactly as the Caller passed it, as Python's `repr` writes it

## Decisions
- **D1 — The Caller passes the Existing names as an iterable of strings.** Chosen over textkit listing the folder, because listing a folder is I/O, and the constitution keeps every public function pure.
- **D2 — Keep the Title's letter case and join Runs with underscores.** Chosen over reusing the Slug form (lowercase, hyphens), because people browsing a folder read the Title as written, and underscores keep a name readable as one word in shells and file managers.
- **D3 — Avoid a clash with `_N`, the smallest free N from 2, before the extension** (`Report_2.md`). Chosen over `(1)` or `-1`, because brackets and spaces are unsafe in shells and an underscore matches the joiner; starting at 2 reads as "the second Report".
- **D4 — Compare with the Existing names after NFC and `casefold()`.** Chosen over an exact match, because common file systems (macOS, Windows) treat names that differ only in case, or in how an accent is written, as the same file.
- **D5 — The extension is optional and must be empty or a dot followed by letters or digits.** Chosen over appending any string, which could bring back unsafe characters such as `/`, and over parsing an extension from the Title, because the Caller knows the file type. Since the Caller passes it, it is checked here, at the boundary.
- **D6 — The part before the extension is at most 50 characters, suffix included.** Chosen over 255 bytes or no limit, because it matches a Slug and leaves room under every common file-system limit; the extension is left out so that it is never cut.
- **D7 — Reject a Title with no letters or digits with `ValueError`.** Chosen over a placeholder such as `untitled`, because placeholders collide quietly; the Caller decides what to fall back to.

## Implementation

**Components used:** [Run splitting](../components/run-splitting.md)

- `textkit/file_names.py` holds `file_name(title: str, existing: Iterable[str] = (), extension: str = "") -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `slugify` and `word_count`.
- Flow: check the extension first (D5). It is valid when it is `""`, or when `len(extension) >= 2`, `extension[0] == "."` and `extension[1:].isalnum()`; otherwise raise `ValueError(f"extension is not valid: {extension!r}")`. Then `runs = split_runs(title)`; if empty, raise `ValueError(f"title has no letters or digits: {title!r}")` (D7). Build a set of taken names: `unicodedata.normalize("NFC", name).casefold()` for each Existing name. Try the candidate `fit_runs(runs, "_", _MAX_LENGTH) + extension`; while its NFC-casefolded form is in the set, try `fit_runs(runs, "_", _MAX_LENGTH - len(suffix)) + suffix + extension` with `suffix = f"_{n}"` for n = 2, 3, ….
- The limit is a private module constant, `_MAX_LENGTH = 50`, not exported.
- Standard library only (`unicodedata`); no state, no I/O. The loop always ends, because the Existing names are finite.
- No check for non-`str` input: the type hints say what `file_name` takes.
- Risk: a Title whose Runs include `_2` patterns, such as `"Report 2"`, gives `Report_2`, which looks like a suffix. This follows from D2 and D3 and is accepted.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
| AC2 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
| AC3 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
| AC4 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
| AC5 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
| AC6 | `tests/test_file_names.py` | `textkit/file_names.py` `file_name` |
