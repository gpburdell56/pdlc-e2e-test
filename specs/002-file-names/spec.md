# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:002-file-names`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Summary
`textkit.safe_filename` turns a Title into a File name that is safe on common file systems and isn't among the Existing names the Caller passes. It keeps the Title's capitals, so `"Crème Brûlée: Q3 Report"` with the Extension `".pdf"` gives `Creme_Brulee_Q3_Report.pdf`. The Caller reads the folder itself; textkit does no I/O.

## Goals
- A Caller gets the same File name for the same Title, Extension, Existing names and limit every time.
- The File name never matches an Existing name, ignoring case, so a new file never overwrites an old one.
- A Title gives the same ASCII parts in its File name as in its Slug; only the case and the joining character differ.
- The File name is at most 100 characters unless the Caller chooses another limit.

## Non-goals
- Reading or writing files or folders. The Caller collects the Existing names and saves the file.
- Keeping non-ASCII letters in the File name.
- Protecting against another program taking the File name between the call and the save.

## User journey
1. **Caller** reads the names of the files in the target folder.
2. **Caller** imports `safe_filename` from `textkit` and passes a Title, an Extension and those Existing names. → AC1, AC2
3. **Caller** gets back a File name such as `Creme_Brulee_Q3_Report.pdf`: the Title's ASCII parts with their case kept, joined by underscores, then the Extension. → AC1, AC2
4. **Caller** passes a Title whose File name is taken, such as `"Report"` when `report.PDF` and `Report_2.pdf` exist, and gets back `Report_3.pdf`. → AC3
5. **Caller** passes a long Title and gets back a File name of at most 100 characters, suffix and Extension included. → AC5
6. **Caller** saves the file under that File name.

**Alternatives and failures**
- The folder is empty: the Caller passes no Existing names and gets the File name with no suffix. → AC1
- The Title is a Windows reserved name such as `"con"`: the Caller gets `con_2`. → AC4
- The Caller passes `max_length=40` for a shorter File name (→ AC5), or `max_length=None` for no limit (→ AC6).
- The Caller passes a `max_length` that isn't an `int` or `None`, or is below 1: the Caller gets a TypeError or a ValueError. → AC7
- The limit is too small for any free File name, such as `max_length=4` with `".pdf"`: the Caller gets a ValueError. → AC8
- The Title has nothing that can go in a File name (`""`, `"!!!"`, `"日本語"`): the Caller gets a ValueError whose message shows that Title. → AC9
- The Caller passes a value of the wrong type, such as `None` as the Title or a single `str` as the Existing names: the Caller gets a TypeError. → AC10
- The Caller passes a malformed Extension such as `"pdf"` or `".p/f"`: the Caller gets a ValueError. → AC11

## Requirements & acceptance criteria

### AC1 — Title becomes a File name
- **Given** a Title that has at least one ASCII part, an Extension (`""` by default), and Existing names (none by default) that don't include the result
- **When** the Caller calls `textkit.safe_filename(title, extension=extension, existing=existing)`
- **Then** it returns the Title's ASCII parts, case kept, joined by single underscores, followed by the Extension as given. If that File name is longer than the limit, `safe_filename` cuts it as AC5 says.

### AC2 — A File name has the same ASCII parts as the Slug
- **Given** a Title that has at least one ASCII part and whose File name isn't a Windows reserved name (AC4)
- **When** the Caller calls `safe_filename(title, max_length=None)` and `slugify(title, max_length=None)`
- **Then** the File name, lowercased and with each underscore replaced by a hyphen, equals the Slug.

### AC3 — A taken File name gets the lowest free number
- **Given** a Title and Existing names that include the File name AC1 gives, compared ignoring case (`report.pdf` matches `Report.pdf`)
- **When** the Caller calls `safe_filename(title, extension=extension, existing=existing)`
- **Then** it tries `_2`, `_3`, … in turn between the joined ASCII parts and the Extension, and returns the first File name that no Existing name matches, ignoring case.

### AC4 — Windows reserved names count as taken
- **Given** a Title whose File name, without its Extension, is `CON`, `PRN`, `AUX`, `NUL`, `COM1` to `COM9` or `LPT1` to `LPT9`, in any case
- **When** the Caller calls `safe_filename(title, ...)`
- **Then** that File name counts as taken, and AC3 finds the next one (`"con"` gives `con_2`).

### AC5 — A long File name is cut on an ASCII part boundary
- **Given** a Title, and a limit: `max_length`, 100 by default, or an `int` `n` of 1 or more that the Caller passes
- **When** the Caller calls `safe_filename(title, ...)` or `safe_filename(title, ..., max_length=n)`
- **Then** the whole File name, suffix and Extension included, is no longer than the limit. The joined ASCII parts are cut, as the Name builder's G2 says, to the room the limit leaves after the suffix and Extension; the suffix and Extension are never cut. Each File name AC3 tries is cut this way before it is compared with the Existing names.

### AC6 — The Caller can turn the limit off
- **Given** a Title
- **When** the Caller calls `safe_filename(title, ..., max_length=None)`
- **Then** there is no limit and the joined ASCII parts come back whole.

### AC7 — A bad limit is rejected
- **Given** a `max_length` that isn't an `int` or `None` (a `bool` counts as not an `int`), or an `int` below 1
- **When** the Caller calls `safe_filename(title, max_length=value)`
- **Then** it raises the TypeError or ValueError that the Name builder's G3 says.

### AC8 — A limit with no room for a free File name is rejected
- **Given** a limit that leaves less than one character for the ASCII parts once the Extension and the suffix of the File name AC3 would try are counted
- **When** the Caller calls `safe_filename(title, ...)`
- **Then** it raises ValueError with a message that says no free File name fits within `max_length`.

### AC9 — A Title with no usable characters is rejected
- **Given** a Title that has no ASCII part
- **When** the Caller calls `safe_filename(title, ...)`
- **Then** it raises ValueError with a message that says the Title has no letters or digits that can make a File name, and shows the whole Title as given, as Python's `repr` writes it.

### AC10 — Values of the wrong type are rejected
- **Given** a Title or Extension that isn't a `str`, Existing names that are a `str` or `bytes` or can't be iterated, or Existing names that hold a value that isn't a `str`
- **When** the Caller calls `safe_filename(...)`
- **Then** it raises TypeError with a message that names the argument and the type it got.

### AC11 — A malformed Extension is rejected
- **Given** an Extension that isn't `""` and isn't one or more groups of a `.` followed by one or more ASCII letters or digits (`".pdf"` and `".tar.gz"` are well formed; `"pdf"`, `"."`, `".p f"` and `".p/f"` are not)
- **When** the Caller calls `safe_filename(title, extension=value)`
- **Then** it raises ValueError with a message that shows the Extension, as Python's `repr` writes it.

## Decisions
- **D1 — One function, `safe_filename(title, *, extension="", existing=(), max_length=100)`, in its own module `textkit/filename.py`.** Chosen over `unique_filename`, or two functions (one that makes the name, one that makes it unique), because a Caller that forgets the second step overwrites files. Keyword-only arguments keep calls readable and stop the Existing names and Extension being swapped.
- **D2 — Keep the Title's case and join ASCII parts with underscores.** Chosen over lowercase with hyphens (as in a Slug) or keeping spaces, because people read these names, and underscores need no quoting in shells.
- **D3 — Compare with Existing names ignoring case, and add the lowest free `_2`, `_3`, … before the Extension.** Chosen over comparing case exactly, or adding a timestamp or random text, because macOS and Windows file systems ignore case by default, and the lowest number gives the same result every time.
- **D4 — Windows reserved names count as taken.** Chosen over adding a prefix or ignoring them, because one rule (the suffix) handles both taken and reserved names, and a file saved under `CON` fails on Windows.
- **D5 — Limit the whole File name to 100 characters by default, suffix and Extension included, with `max_length` to change it or `None` for no limit; raise ValueError when no free File name fits.** Chosen over a fixed 255-byte limit or no limit, because long names break paths on some systems and are hard to read, and a Caller can't safely cut a File name after the suffix is added.
- **D6 — Keep the Extension as given, and reject one that isn't dot-led groups of ASCII letters and digits.** Chosen over lowercasing it or cleaning it with the File name rules, because the Caller usually passes a fixed Extension, and silently changing a bad one would hide the Caller's mistake.
- **D7 — Reject wrong types with TypeError, including a single `str` passed as the Existing names, and a Title with no ASCII part with ValueError that shows the Title.** Chosen over iterating a `str` one character at a time, or returning a fallback such as `untitled`, because both hide a Caller's mistake, and the errors match `slugify`'s.

## Implementation

**Components used:** [Name builder](../components/name-builder.md)

- `textkit/filename.py` defines `safe_filename(title: str, *, extension: str = "", existing: Iterable[str] = (), max_length: int | None = 100) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `slugify`.
- Steps, standard library only:
  1. Check types (AC10): `title` and `extension` must be `str`. `existing` must not be a `str` or `bytes`, and must be iterable: read it once with `names = list(existing)`, so a generator works, and turn a `TypeError` from that into a TypeError naming `existing`. Every item of `names` must be a `str`. Then `check_max_length(max_length)` from the Name builder (AC7).
  2. Check `extension` against `re.fullmatch(r"(?:\.[A-Za-z0-9]+)*", extension)` (AC11).
  3. `parts = ascii_parts(title)`; if it is empty, raise `ValueError` with `{title!r}` in the message (AC9).
  4. `taken = {name.casefold() for name in names}`.
  5. For `n = 1, 2, 3, …`: `suffix = "" if n == 1 else f"_{n}"`. `room` is `None` if `max_length` is `None`, otherwise `max_length - len(suffix) - len(extension)`; raise `ValueError` if `room` is below 1 (AC8). `stem = join_within(parts, "_", room)`. The candidate is `stem + suffix + extension`. Return it unless `candidate.casefold()` is in `taken` or `(stem + suffix).upper()` is a Windows reserved name (AC3, AC4, AC5).
- The loop ends: with no limit, each step gives a different candidate and there are finitely many Existing names; with a limit, the suffix grows until a candidate is free or `room` drops below 1 (AC8).
- A cut stem can match an Existing name that the whole stem didn't; that is why each candidate is cut before the comparison (AC5).
- `README.md` mentions `safe_filename`, its arguments and its 100-character default limit (constitution: Definition of done, additions).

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
| AC10 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC11 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
