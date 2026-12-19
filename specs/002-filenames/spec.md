# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:002-filenames`); history is in git. `/build` always works from the current version. Keep within the Spec limits in `specs/constitution.md`.

## Summary
A *Library user* turns a *Title* into a *File name* with one call to `safe_filename`. They pass the *Existing file names* in the target folder. The result is safe on common file systems and keeps the *Title*'s case. It never matches one of the *Existing file names*, even if only the letter case differs, so saving under it overwrites nothing. The same *Title*, *Existing file names*, extension and length limit always give the same *File name*.

## Goals
- One predictable, tested way to make a *File name* from a *Title*.
- Accents, symbols and length are handled by the same rules as a *Slug*. Only the case and the joining character differ.
- A *File name* never clashes with one of the *Existing file names* or with a name Windows reserves.
- A *Title* that can't make a *File name* fails loudly.

## Non-goals
- Reading or writing the file system: the *Library user* lists the folder and saves the file.
- Spelling out letters from other scripts in ASCII (for example `Ж` → `zh`).
- Keeping a *File name* free between the call and the save, if another program writes to the folder in between.

## User journey
1. **Library user** reads the names in the target folder, such as `["Report.md", "notes.txt"]`, and passes them as the *Existing file names* to `safe_filename`, with a *Title* such as `"Café: Hello, World!"` and `extension=".md"`. → AC1, AC2
2. **Library user** gets back the *File name* `"Cafe_Hello_World.md"`, which is free. → AC1
3. **Library user** saves the document under that *File name*. → AC1

**Alternatives and failures**
- The **Library user** gives no *Existing file names*, the first time anything is saved: they get the *File name* without a suffix. → AC1
- The *File name* is taken, even in a different case, such as `"report"` with `"Report.md"` already there: the **Library user** gets `report_2.md`, or the first free one of `_3`, `_4`… → AC2
- The *Title* gives a name Windows reserves, such as `"Con"`: the **Library user** gets `Con_2`. → AC3
- The *Title* is long: the **Library user** gets a *File name* of at most 50 characters, suffix and extension included. They can pass `max_length` for a different limit, or `max_length=None` for no limit. → AC4
- The limit is too small to fit any free *File name* with the extension: the **Library user** gets a `ValueError`. → AC5
- The *Title* has no letters or digits that can appear in a *File name*, such as `"!!!"` or `"日本"`: the **Library user** gets a `ValueError` that shows the *Title*, and picks their own fallback. → AC6
- The **Library user** passes an argument of the wrong type, such as a *Title* of `None` or a single str as the *Existing file names*: they get a `TypeError`. → AC7
- The **Library user** passes an extension that is not empty and not a dot followed by letters and digits, such as `"md"` or `".m/d"`: they get a `ValueError`. → AC8

## Requirements & acceptance criteria

### AC1 — Runs from the Title joined by underscores, then the extension
- **Given** a *Title* whose runs from the [Name cleaner](../components/name-cleaner.md) (G1, G2) are not empty
- **And** a *File name* made from them that is free (AC2, AC3)
- **When** the **Library user** calls `safe_filename(title, existing)`, with or without `extension`
- **Then** the result is the runs, in order and in their own case, joined by single underscores and cut to length as AC4 says, followed by `extension` exactly as given (`""` by default)
- **And** so `safe_filename("Café: Hello, World!")` gives `Cafe_Hello_World`, and with `extension=".md"` it gives `Cafe_Hello_World.md`

### AC2 — A taken File name gets the first free suffix
- **Given** a *File name* from AC1 that matches one of the *Existing file names*, compared after `casefold()` on both, so `report.md` and `Report.md` match
- **When** the **Library user** calls `safe_filename(title, existing, ...)`
- **Then** the result is the first free *File name* made from the runs, the suffix `_2`, `_3`, `_4`… and then the extension, each fitted as AC4 says, so `safe_filename("report", ["Report.md"], extension=".md")` gives `report_2.md`
- **And** *Existing file names* with another extension don't count as a match, so `safe_filename("report", ["report.txt"], extension=".md")` gives `report.md`

### AC3 — Names Windows reserves count as taken
- **Given** a *File name* whose part before the extension, after `casefold()`, is `con`, `prn`, `aux`, `nul`, `com1` to `com9` or `lpt1` to `lpt9`
- **When** the **Library user** calls `safe_filename(title, existing, ...)`
- **Then** that *File name* counts as taken, as in AC2, so `safe_filename("Con", extension=".txt")` gives `Con_2.txt`

### AC4 — The whole File name fits the maximum length
- **Given** a maximum length, which is `max_length` if the **Library user** passes it and 50 otherwise
- **When** the **Library user** calls `safe_filename(title, existing, ...)`
- **Then** each *File name* tried in AC1 to AC3 is the runs joined by underscores and fitted to the maximum length minus the length of the suffix (`""` or `_n`) and of the extension, by the [Name cleaner](../components/name-cleaner.md) (G3). So the whole *File name* is no longer than the maximum length
- **And** given `max_length=None`, no run is shortened or dropped

### AC5 — No room for a File name raises ValueError
- **Given** a maximum length (AC4) that leaves fewer than 1 character for the runs, once the suffix and extension of the next *File name* to try are taken off
- **When** the **Library user** calls `safe_filename(title, existing, ...)`
- **Then** it raises `ValueError` with the message `no free file name fits in max_length ` followed by the maximum length, such as `no free file name fits in max_length 3`

### AC6 — A Title with nothing usable raises ValueError
- **Given** a *Title* whose runs from the [Name cleaner](../components/name-cleaner.md) are empty, such as `""`, `"   "`, `"!!!"` or `"日本"`
- **When** the **Library user** calls `safe_filename(title, ...)`
- **Then** it raises `ValueError` with the message `title has no letters or digits that can appear in a file name: ` followed by `repr()` of the *Title* as given, such as `title has no letters or digits that can appear in a file name: '!!!'`

### AC7 — Arguments of the wrong type raise TypeError
- **Given** a `title` that is not a `str`, an `existing` that is a `str` or can't be iterated, an `existing` that holds something other than a `str`, or an `extension` that is not a `str`
- **When** the **Library user** calls `safe_filename`
- **Then** it raises `TypeError` with a message that names the argument and the type it got: `title must be a str, not int`, `existing must be an iterable of str, not str` (also for anything that can't be iterated, such as `existing must be an iterable of str, not NoneType`), `existing must hold only str, not int` or `extension must be a str, not NoneType`
- **And** a wrong `max_length` is rejected as the [Name cleaner](../components/name-cleaner.md) says (G4)
- **And** every argument is checked before the *Title*'s content (AC6), so `safe_filename("!!!", "a.md")` raises the `TypeError` for `existing`

### AC8 — An extension must be empty or a dot followed by letters and digits
- **Given** an `extension` that is a `str` but is not `""` and is not one or more parts that are each a dot followed by ASCII letters and digits, such as `"md"`, `"."`, `".m/d"` or `".md "`
- **When** the **Library user** calls `safe_filename(title, extension=value)`
- **Then** it raises `ValueError` with the message `extension must be empty or a dot followed by ASCII letters and digits, not ` followed by `repr()` of the value
- **And** `".md"`, `".TXT"` and `".tar.gz"` are accepted

## Decisions
- **D1 — Share the cleaning, cutting and `max_length` check with `slugify` through the [Name cleaner](../components/name-cleaner.md).** Chosen over copying the rules from `slugify` (two copies drift apart) and calling `slugify` and changing its output (it has already lost the case). *(Assumed (headless))*
- **D2 — The *Library user* passes the *Existing file names* as any iterable of `str`, `()` by default. A single `str` is rejected.** Chosen over listing a folder path inside the function, because public functions are pure (constitution). A single `str` is rejected because iterating it would give its characters, not names. *(Assumed (headless))*
- **D3 — Clashes get `_2`, `_3`…, and the first free one wins. Names are compared after `casefold()`.** Chosen over `_1`, `_2`… (the first copy is the plain name, so the second is `_2`) and ` (2)` (adds a space and brackets, which a *File name* never holds). Chosen over comparing case-sensitively, because macOS and Windows treat `Report.md` and `report.md` as the same file. *(Assumed (headless))*
- **D4 — A keyword-only `extension`, appended as given after any suffix, and checked against `(\.[A-Za-z0-9]+)*`.** Chosen over no extension support (the cap and the clash check would not cover the extension) and splitting it off the *Title* (a *Title* such as `"v1.2 notes"` has no extension). It is checked because an extension such as `"/../x"` would make the result unsafe. `"md"` without a dot is rejected, not fixed, so a mistake is seen. *(Assumed (headless))*
- **D5 — Cap the whole *File name*, suffix and extension included, at 50 characters by default. `max_length` sets a different limit and `None` turns it off.** Chosen over a larger default such as 100 (one rule for *Slugs* and *File names*) and no cap by default (long names break on some file systems and tools). The suffix and extension are inside the cap so the result always fits. *(Assumed (headless))*
- **D6 — Names Windows reserves (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`) count as taken.** Chosen over ignoring them (the file can't be saved on Windows) and raising an error (a valid *Title* would fail). *(Assumed (headless))*
- **D7 — A *Title* with nothing usable raises `ValueError` that shows the *Title*. Arguments of the wrong type raise `TypeError` that names the argument and its type.** Chosen over a stand-in name such as `untitled`, because every such *Title* would share one name. This also matches `slugify`. *(Assumed (headless))*
- **D8 — `safe_filename(title: str, existing: Iterable[str] = (), *, extension: str = "", max_length: int | None = 50) -> str` in `textkit/__init__.py`.** Chosen over a separate public module, because `slugify` and `word_count` live there. `extension` and `max_length` are keyword-only so a bare value can't land in the wrong place. *(Assumed (headless))*

## Implementation

**Components used:** [Name cleaner](../components/name-cleaner.md)

`safe_filename` lives in `textkit/__init__.py` next to `slugify`, with type hints and a docstring (constitution). It uses only the standard library and the *Name cleaner* helpers from `textkit/_name_cleaner.py`:

1. Check the arguments in order (AC7, AC8): `title` is a `str`; `existing` is not a `str` and can be iterated (catch the `TypeError` from `iter()`), and each item is a `str`; `extension` is a `str` that matches `re.fullmatch(r"(\.[A-Za-z0-9]+)*", extension)`; `check_max_length(max_length)`. Collect `{name.casefold() for name in existing}` while checking items. This reads the iterable once, so a generator works.
2. `runs = name_runs(title)`. If empty, raise the `ValueError` from AC6, using `title` as given.
3. For `n = 1, 2, 3, …`: `suffix = "" if n == 1 else f"_{n}"`. If `max_length` is not `None`, `room = max_length - len(suffix) - len(extension)`; if `room < 1`, raise the `ValueError` from AC5. Otherwise `stem = fit_runs(runs, "_", room)`, or `fit_runs(runs, "_", None)` when `max_length` is `None` (AC4). `candidate = stem + suffix + extension`. Return it unless `candidate.casefold()` is in the taken set or `(stem + suffix).casefold()` is a reserved name (AC1–AC3).

The loop ends: each taken name blocks at most one suffix, and a name with a suffix is never a reserved name, so at most one more suffix than there are *Existing file names* is tried. With a `max_length`, the room shrinks as the suffix grows, so AC5 may raise before then. Each suffix can shorten the stem, so `_10` may give a shorter stem than `_9`; the clash check always uses the full candidate.

`README.md` describes `safe_filename`, its arguments, defaults and errors (constitution: definition of done).

Risks: the *File name* can be taken between the call and the save if another program writes to the folder. Two *Titles* that differ only after the limit give the same stem, and the suffix then keeps them apart.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_safe_filename.py` `JoinRunsTest` | `textkit/__init__.py` `safe_filename` |
| AC2 | `tests/test_safe_filename.py` `ClashSuffixTest` | `textkit/__init__.py` `safe_filename` |
| AC3 | `tests/test_safe_filename.py` `ReservedNameTest` | `textkit/__init__.py` `safe_filename` |
| AC4 | `tests/test_safe_filename.py` `LengthCapTest` | `textkit/__init__.py` `safe_filename` |
| AC5 | `tests/test_safe_filename.py` `NoRoomTest` | `textkit/__init__.py` `safe_filename` |
| AC6 | `tests/test_safe_filename.py` `EmptyTitleTest` | `textkit/__init__.py` `safe_filename` |
| AC7 | `tests/test_safe_filename.py` `WrongTypeTest` | `textkit/__init__.py` `safe_filename` |
| AC8 | `tests/test_safe_filename.py` `BadExtensionTest` | `textkit/__init__.py` `safe_filename` |
