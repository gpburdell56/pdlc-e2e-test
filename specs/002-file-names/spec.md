# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:002-file-names`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Summary
`textkit.safe_filename` turns a Title into a File name that is safe on common file systems, reads like the Title, and matches none of the Taken names the Caller passes, letter case ignored. A Caller that saves documents, exports or uploads under their Title gets a file name in one call, with no cleanup or numbering code of its own. The File name is at most 50 characters by default, its Extension and any number included.

## Goals
- A Caller gets a readable, safe and unique File name in one call.
- The same Title, Taken names, Extension and limit always give the same File name.
- The File name never matches a Taken name, letter case ignored, and is never a Reserved device name.
- Accents and symbols are handled exactly as in the Title's Slug, apart from letter case and the joining character.

## Non-goals
- Looking at the file system. The function does no I/O: the Caller reads the Taken names and creates the file itself.
- Handling two Callers that choose a name for the same folder at the same moment. The Caller handles a file that appears between the call and the file's creation.
- Keeping non-ASCII letters in the File name.
- Folder paths: the result is one File name, never a path.

## User journey
1. **Caller** imports `safe_filename` from `textkit`, passes it a Title, and gets back a File name (`"Crème Brûlée!"` → `"Creme_Brulee"`). → AC1
2. **Caller** passes an Extension, such as `".pdf"`, and gets back `"Creme_Brulee.pdf"`. → AC2
3. **Caller** reads the names of the files already in the target folder and passes them as Taken names. → AC4
4. **Caller** gets back the first free File name: `"Report_2.pdf"` when `"report.PDF"` is taken. → AC4
5. **Caller** passes a long Title and gets back a File name of at most 50 characters, Extension and number included. → AC6
6. **Caller** creates the file under that File name.

**Alternatives and failures**
- The Title gives a Reserved device name (`"CON"`, `"nul"`): the Caller gets the next numbered name, such as `"CON_2"`. → AC5
- The Caller passes `max_length=255` for another limit, or `max_length=None` for no limit. → AC6
- The limit leaves no room for one character before the number and Extension: the Caller gets a ValueError. → AC7
- The Caller passes a `max_length` that isn't an `int` or `None`, or is below 1: the Caller gets a TypeError or a ValueError. → AC8
- The Caller passes an extension that isn't an Extension (`"pdf"`, `"."`, `".p df"`, `"/x"`): the Caller gets a ValueError. → AC3
- The Title has no letters or digits that can make a File name (`""`, `"!!!"`, `"日本語"`): the Caller gets a ValueError whose message shows that Title. → AC9
- The Caller passes a `title`, an item of `taken` or an `extension` that isn't a `str`, or passes one `str` as `taken`: the Caller gets a TypeError. → AC10

## Requirements & acceptance criteria

### AC1 — Title becomes a File name
- **Given** a Title that gives at least one Title part, and no Taken names
- **When** the Caller calls `textkit.safe_filename(title)`
- **Then** it returns a File name: the Title's Title parts, as **Title splitting** G1 gives them, with their letter case kept and joined by single underscores (`"Crème Brûlée!"` → `"Creme_Brulee"`, `"Report 2"` → `"Report_2"`). If that File name is longer than the limit, it is cut as AC6 says; if it is a Reserved device name, AC5 applies.

### AC2 — The Extension is added as given
- **Given** a Title and an `extension` that is `""` or an Extension
- **When** the Caller calls `safe_filename(title, extension=extension)`
- **Then** the File name ends with the Extension exactly as given, letter case kept (`".PDF"` stays `".PDF"`). `""`, the default, adds nothing.

### AC3 — An extension that isn't an Extension is rejected
- **Given** an `extension` that is a `str` but is neither `""` nor an Extension
- **When** the Caller calls `safe_filename(title, extension=extension)`
- **Then** it raises ValueError with a message that contains `extension must be empty or a '.' followed by letters and digits` and shows the extension as Python's `repr` writes it.

### AC4 — A taken name gets the first free number
- **Given** a Title, an Extension or `""`, and Taken names
- **When** the Caller calls `safe_filename(title, taken=names, extension=extension)`
- **Then** if the File name from AC1 and AC2 matches no Taken name, letter case ignored and Extension included, it comes back unchanged. Otherwise it returns the File name with `_n` added before the Extension, for the smallest `n` of 2 or more that gives a File name matching no Taken name (`"Report.pdf"` and `"report_2.PDF"` taken → `"Report_3.pdf"`).

### AC5 — A Reserved device name counts as taken
- **Given** a Title whose File name, without its Extension, is a Reserved device name (`"CON"`, `"nul"`, `"Com1"`)
- **When** the Caller calls `safe_filename(title)`, with or without an Extension
- **Then** that File name counts as taken, so AC4 adds a number (`"nul"` with `".txt"` → `"nul_2.txt"`).

### AC6 — A long File name is cut, keeping room for the number and the Extension
- **Given** a Title, and a limit: `max_length`, 50 by default, an `int` of 1 or more that the Caller passes, or `None`
- **When** the Caller calls `safe_filename(title, max_length=limit)`
- **Then** with `None` there is no limit. Otherwise the whole File name, number and Extension included, is no longer than the limit: the Title parts are joined by underscores within the limit minus the length of the number (`_n`, if any) and the Extension, as **Title splitting** G2 says, and the number and Extension are then added whole. Each numbered name AC4 tries is cut this way.

### AC7 — A limit with no room for the Title is rejected
- **Given** a `max_length` that leaves less than one character for the Title parts once the Extension, and the number AC4 needs, are counted
- **When** the Caller calls `safe_filename(title, taken=names, extension=extension, max_length=n)`
- **Then** it raises ValueError with a message that contains `max_length is too small for the extension and number`.

### AC8 — A bad limit is rejected
- **Given** a `max_length` that isn't an `int` or `None` (a `bool` counts as not an `int`), or an `int` below 1
- **When** the Caller calls `safe_filename(title, max_length=value)`
- **Then** it raises TypeError or ValueError as **Title splitting** G3 says.

### AC9 — A Title with no Title parts is rejected
- **Given** a Title that gives no Title parts (`""`, `"   "`, `"!!!"`, `"日本語"`)
- **When** the Caller calls `safe_filename(title)`
- **Then** it raises ValueError with a message that contains `has no letters or digits that can make a file name` and shows the whole Title as given, as Python's `repr` writes it.

### AC10 — Input of the wrong type is rejected
- **Given** a `title`, an item of `taken` or an `extension` that isn't a `str`, a `taken` that isn't iterable, or a `taken` that is itself a `str` or `bytes`
- **When** the Caller calls `safe_filename`
- **Then** it raises TypeError with a message that names the argument and the type it got.

## Decisions
- **D1 — Build the File name from the Title's Title parts, letter case kept, joined by underscores, using Title splitting.** Chosen over calling `slugify` and swapping hyphens (that loses letter case) or rules of its own, because the File name should read like the Title, and its accents and symbols must match the Title's Slug.
- **D2 — Add `_2`, `_3`, … before the Extension, using the first free number.** Chosen over starting at `_1`, `" (2)"`, or a random suffix, because the result stays a File name, reads naturally (the unnumbered name is the first), and is the same every time.
- **D3 — Compare whole File names, Extension included, with letter case ignored (`str.casefold`).** Chosen over comparing only the part before the Extension, or comparing with letter case, because macOS and Windows treat `Report.pdf` and `report.pdf` as one file, while `Report.pdf` and `Report.txt` can share a folder.
- **D4 — A Reserved device name counts as taken.** Chosen over ignoring it, or raising ValueError, because Windows can't create such a file, and the Caller still gets a usable name without handling another error.
- **D5 — Limit the whole File name to 50 characters by default, with `max_length` to set another `int` or `None` for no limit; the cut keeps room for the number and the Extension, and a limit with no room left raises ValueError.** Chosen over no limit or a fixed 255, because it matches Slugs, the Caller can pass 255 when it wants the file system's limit, and a File name never comes back too long or with a cut Extension.
- **D6 — The extension must be `""` or an Extension, and is added exactly as given.** Chosen over adding a missing `.` or accepting any `str`, because a guessed dot hides the Caller's mistake, and an extension with `/`, spaces or other symbols would make the File name unsafe.
- **D7 — `taken` is any iterable of `str`, except a single `str` or `bytes`, which raises TypeError.** Chosen over accepting only a `set` or `list`, or accepting a `str`, because a Caller may pass a list, a set or a generator of names, but one `str` would be read as its characters without anyone noticing.
- **D8 — The function is `safe_filename(title, taken=(), extension="", max_length=50)`, in its own module `textkit/filename.py`, with `taken`, `extension` and `max_length` as keyword-only arguments.** Chosen over names such as `filenamify` or one positional argument list, because the name says what the result is, keyword-only arguments keep calls readable, and one module per capability matches `textkit/slug.py`.

## Implementation

**Components used:** [Title splitting](../components/title-splitting.md)

- `textkit/filename.py` defines `safe_filename(title: str, *, taken: Iterable[str] = (), extension: str = "", max_length: int | None = 50) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `slugify`.
- Steps, standard library only:
  1. Check types (AC10), in order: `title` is a `str`; `extension` is a `str`; `taken` is not a `str` or `bytes`, and iterating it raises no TypeError; each Taken name is a `str`. Build `taken_folded = {name.casefold() for name in taken}` while checking, so a generator is read once. Then call `check_limit(max_length)` (AC8).
  2. Check the extension against `re.fullmatch(r"(\.[A-Za-z0-9]+)+", extension)` unless it is `""` (AC3).
  3. Call `title_parts(title)`. If it is empty, raise `ValueError` with `{title!r}` in the message (AC9).
  4. For `n` = 1, 2, 3, …: the number is `""` for 1 and `f"_{n}"` otherwise. If `max_length` is `None`, the room is `None`; otherwise the room is `max_length - len(number) - len(extension)`, and a room below 1 raises `ValueError` (AC7). Build `stem = join_parts(parts, "_", room) + number` and `name = stem + extension`. Return `name` if `name.casefold()` isn't in `taken_folded` and `stem.upper()` isn't a Reserved device name (AC4, AC5, AC6).
- The loop ends: each `n` gives a different name, so it stops within `len(taken_folded) + 2` tries, or raises once the number leaves no room.
- `RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}` holds the Reserved device names.
- `README.md` mentions `safe_filename`, its arguments and its 50-character default limit (constitution: Definition of done, additions).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename`; `textkit/__init__.py` |
| AC2 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC3 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC4 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC5 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename`, `RESERVED` |
| AC6 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC7 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC8 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC9 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
| AC10 | `tests/test_safe_filename.py` | `textkit/filename.py` `safe_filename` |
