# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:002-file-names`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Summary
`textkit.safe_filename` turns a Title into a File name that keeps the Title's case and is not one of the Existing names, so a Caller can save a document without writing its own clean-up and collision loop. The File name is at most 50 characters by default, extension and number included. textkit does no I/O: the Caller lists the folder and passes the Existing names.

## Goals
- A Caller gets the same File name for the same Title, extension, Existing names and limit every time.
- The File name is never one of the Existing names, compared without regard to case, so it is safe on macOS and Windows as well as Linux.
- People who read the folder see the Title's words and case (`Creme_Brulee_Recipe.pdf`).
- A Title that can't make a File name fails loudly, never with an empty or made-up name.

## Non-goals
- Reading the folder or writing the file. The Caller does all I/O.
- Keeping non-ASCII letters in the File name.
- Extensions with more than one dot, such as `.tar.gz`.
- Protecting against another program that creates the same file between the call and the save.

## User journey
1. **Caller** lists the folder it will save to, imports `safe_filename` from `textkit`, passes a Title, those Existing names and an extension, and gets back a File name as a `str`. → AC1, AC3
2. **Caller** passes the Title `"Crème Brûlée Recipe"`, the extension `".pdf"` and no Existing names, and gets back `"Creme_Brulee_Recipe.pdf"`. → AC1, AC3
3. **Caller** passes the Title `"Report"` and the extension `"pdf"`, with `"report.PDF"` among the Existing names, and gets back `"Report_2.pdf"`. → AC2, AC3
4. **Caller** passes a long Title and gets back a File name of at most 50 characters, extension included, with the File name stem cut between parts. → AC6
5. **Caller** saves the document under that File name.

**Alternatives and failures**
- The Title gives a name Windows reserves, such as `"Con"`: the Caller gets `"Con_2"`. → AC4
- The Caller passes `max_length=100` for a longer limit, or `max_length=None` for no limit. → AC6
- The Caller passes a `max_length` that isn't an `int` or `None`, or is too small to hold a one-character File name stem and the extension: the Caller gets a TypeError or a ValueError. → AC8
- Every File name that fits within `max_length` is taken: the Caller gets a ValueError. → AC9
- The extension is malformed (`".tar.gz"`, `"p d f"`, `"."`) or isn't a `str`: the Caller gets a ValueError or a TypeError. → AC3
- The Title has nothing that can go in a File name (`""`, `"!!!"`, `"日本語"`): the Caller gets a ValueError whose message shows that Title. → AC5
- The Caller passes a Title that isn't a `str`, or Existing names that aren't an iterable of `str` (a single `str` included): the Caller gets a TypeError. → AC7

## Requirements & acceptance criteria

### AC1 — Title becomes a File name
- **Given** a Title that gives at least one run under ASCII parts G1, and a resulting File name that isn't taken: it isn't among the Existing names (AC2) and its File name stem isn't a name Windows reserves (AC4)
- **When** the Caller calls `textkit.safe_filename(title, existing_names)`
- **Then** it returns a File name whose File name stem is those runs, case kept, joined by single underscores, followed by the extension as AC3 says. If that File name is longer than the limit, `safe_filename` cuts it as AC6 says.

### AC2 — A taken File name gets the lowest free number
- **Given** Existing names that hold the File name AC1 gives, compared without regard to case
- **When** the Caller calls `safe_filename(title, existing_names)`
- **Then** it returns the File name with `_N` between the File name stem and the extension, where `N` is the lowest number from 2 up whose File name is not among the Existing names, compared without regard to case.

### AC3 — The extension is added with one leading dot, or rejected
- **Given** an `extension`: `""` by default, or a `str` the Caller passes
- **When** the Caller calls `safe_filename(title, existing_names, extension=value)`
- **Then** `""` adds no extension. One or more ASCII letters and digits, with or without one leading dot (`"pdf"`, `".PDF"`), add a dot and those characters with their case kept (`".pdf"`, `".PDF"`). Any other `str` raises ValueError with a message that shows the extension as Python's `repr` writes it. A value that isn't a `str` raises TypeError with a message that names the type it got.

### AC4 — Names Windows reserves count as taken
- **Given** a Title whose File name stem, compared without regard to case, is one of `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9` or `LPT1`–`LPT9`
- **When** the Caller calls `safe_filename(title, existing_names)`
- **Then** that File name counts as taken, so it gets a number as AC2 says (`"Con"` gives `"Con_2"`).

### AC5 — A Title with no usable characters is rejected
- **Given** a Title that gives no run under ASCII parts G1
- **When** the Caller calls `safe_filename(title, existing_names)`
- **Then** it raises ValueError with a message that says the Title has no letters or digits that can make a file name, and shows the whole Title as given, as Python's `repr` writes it.

### AC6 — A long File name is cut to the limit
- **Given** a limit: `max_length`, 50 by default, or an `int` the Caller passes, or `None`
- **When** the Caller calls `safe_filename(title, existing_names, max_length=value)`
- **Then** with `None` there is no limit. Otherwise the whole File name, number and extension included, is at most `max_length` characters: the runs are cut as ASCII parts G2 says, with the underscore as separator and the limit `max_length` minus the length of the `_N` number and of the extension. AC2 checks each File name after this cut.

### AC7 — Input of the wrong type is rejected
- **Given** a Title that isn't a `str`, or Existing names that are a `str` or `bytes`, aren't iterable, or hold a value that isn't a `str`
- **When** the Caller calls `safe_filename(title, existing_names)`
- **Then** it raises TypeError with a message that names the type it got.

### AC8 — A bad limit is rejected
- **Given** a `max_length`
- **When** the Caller calls `safe_filename(title, existing_names, extension=ext, max_length=value)`
- **Then** it is checked as ASCII parts G3 says, with the minimum 1 plus the length of the extension AC3 adds (5 for `".pdf"`, 1 for no extension).

### AC9 — No free File name fits
- **Given** a `max_length` and Existing names such that every File name AC2 and AC6 could give, up to the first whose File name stem would be empty, is taken
- **When** the Caller calls `safe_filename(title, existing_names, max_length=value)`
- **Then** it raises ValueError with a message that says no free file name fits within `max_length`.

## Decisions
- **D1 — The Caller passes the Existing names as an iterable of `str`.** Chosen over a folder path that textkit lists itself, or a callback `is_taken(name)`, because public functions do no I/O (constitution) and a plain collection is the simplest value to pass and test.
- **D2 — Compare File names without regard to case.** Chosen over comparing with case or a Caller option, because macOS and Windows treat `report.pdf` and `Report.pdf` as the same file, and a File name free there is free everywhere.
- **D3 — A taken File name gets `_N`, the lowest free number from 2 up, before the extension.** Chosen over `(N)`, `-N` or a random or time-based part, because underscores already join the File name stem's runs, and the lowest free number is predictable and stays short.
- **D4 — The extension is optional, given with or without one leading dot, made of ASCII letters and digits only, with its case kept; anything else is a ValueError.** Chosen over keeping it exactly as given, cleaning it with ASCII parts, or leaving it to the Caller, because an extension the Caller got wrong should fail loudly, and the number goes before the extension, so textkit must know where it starts.
- **D5 — The whole File name, number and extension included, is at most 50 characters by default, with a `max_length` keyword for another `int` or `None` for no limit; the File name stem is cut to make room.** Chosen over a limit on the File name stem alone, 255 characters, or no limit, because it matches Slugs, keeps names readable in a folder listing, and the Caller never has to cut a name it gets back.
- **D6 — Names Windows reserves count as taken.** Chosen over ignoring them or raising an error, because a File name such as `CON.pdf` can't be saved on Windows, and a number fixes it without the Caller doing anything.
- **D7 — Runs of the File name stem keep their case and are joined by underscores.** Chosen over the Slug style (lowercase, hyphens) or spaces, because people read these names in a folder, and underscores need no quoting in a shell.
- **D8 — Raise TypeError for input of the wrong type, a single `str` or `bytes` as Existing names included, and ValueError for a Title with no usable characters or when no free File name fits.** Chosen over Python's default errors, treating a `str` as its characters, or returning a fallback such as `"untitled"`, because a silent fallback hides the Caller's mistake and can overwrite a file.

## Implementation

**Components used:** [ASCII parts](../components/ascii-parts.md)

- `textkit/filename.py` defines `safe_filename(title: str, existing_names: Iterable[str], extension: str = "", max_length: int | None = 50) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `slugify` and `word_count`.
- Steps, standard library only:
  1. If `title` isn't a `str`, raise `TypeError`. If `existing_names` is a `str` or `bytes`, raise `TypeError`; otherwise call `iter()` on it, turning Python's `TypeError` into one that names the type. Read it once into a `set` of `name.lower()`, raising `TypeError` naming the type of the first value that isn't a `str`.
  2. Check `extension` (AC3): `TypeError` if it isn't a `str`. `""` gives the suffix `""`. Otherwise strip one leading `"."`; what is left must match `[A-Za-z0-9]+` (use `re.fullmatch` with an ASCII-only class, not `str.isalnum`, which accepts non-ASCII letters), else raise `ValueError` with `{extension!r}`, so a lone `"."` is a `ValueError`. The suffix is `"." + rest`.
  3. `check_max_length(max_length, 1 + len(suffix))` (AC8).
  4. `parts = ascii_parts(title)`; if empty, raise `ValueError` with `{title!r}` (AC5).
  5. For `n = 1, 2, 3, …`: `number = "" if n == 1 else f"_{n}"`. If `max_length` is `None`, the stem is `"_".join(parts)`; otherwise the stem budget is `max_length - len(number) - len(suffix)`; if it is below 1, raise `ValueError` (AC9), else the stem is `fit_parts(parts, "_", budget)`. The candidate is `stem + number + suffix`. Return it unless `candidate.lower()` is in the set, or `n == 1` and `stem.upper()` is a reserved name (AC4). Every candidate with a number ends in a digit after an underscore, so it is never a reserved name.
- Keep the reserved names in a module constant: `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`.
- Risk: a very large `existing_names` costs one pass to build the set; each candidate is then a set lookup, so the loop stays fast.
- `README.md` mentions `safe_filename`, its arguments, its 50-character default limit and its errors (constitution: Definition of done, additions).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename`; `textkit/__init__.py` |
| AC2 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC3 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC4 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC5 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC6 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC7 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC8 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC9 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
