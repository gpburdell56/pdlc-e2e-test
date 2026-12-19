# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:002-file-names`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
`textkit.safe_filename` turns a Title into a File name that is safe on common file systems and differs from every one of the Existing names the Caller passes, such as `"Café Menu: 2026!"` into `"Cafe_Menu_2026.md"`. It keeps letter case, joins Groups with underscores and adds a number such as `_2` when the name is taken. The Caller can also ask for a File name of at most a given number of characters. For lower-case Slugs for URLs, see [001-slugs](../001-slugs/spec.md).

## Goals
- A Caller gets the same File name for the same Title, extension, Existing names and maximum length every time.
- The File name never matches one of the Existing names, even when only letter case differs.
- A File name and a Slug made from the same Title have the same Groups, apart from letter case.
- Callers don't need their own file-name code.

## Non-goals
- Reading the folder or creating the file. If another program creates a file with the same name after `safe_filename` returns and before the Caller writes, the Caller handles it.
- Keeping letters that have no ASCII form, such as Chinese or Japanese characters.
- Choosing a separator other than an underscore, or another format for the number.
- A default length cap.

## User journey
1. **Caller** reads the names in the target folder and passes them as the Existing names, with a Title such as `"Café Menu: 2026!"` and an extension such as `".md"`, to `safe_filename` → AC1
2. **Caller** gets back one `str`, a File name such as `"Cafe_Menu_2026.md"`, and writes the file under that name → AC1
3. **Caller** passes a Title whose plain File name is taken, such as `"Report"` when `"Report.md"` exists, and gets `"Report_2.md"`, or `"Report_3.md"` if that is taken too → AC2
4. **Caller** passes Existing names that differ only in case, such as `"report.md"`, and still gets a File name that doesn't clash → AC3
5. **Caller** passes a long Title with a maximum length, such as `max_length=40`, and gets a File name of at most that many characters, number and extension included → AC7

**Alternatives and failures**
- The Title gives a name Windows keeps for devices, such as `"Con"`: the **Caller** gets `"Con_2"` → AC4
- The Title has no letters or digits that can be written in ASCII: the **Caller** gets a `ValueError` whose message shows that Title → AC5
- The **Caller** passes an extension that isn't safe, such as `"/md"` or `"md"`: they get a `ValueError` → AC6
- The **Caller** passes a maximum length below 1: they get a `ValueError` → AC8
- No free File name fits in the maximum length: the **Caller** gets a `ValueError` → AC9

## Requirements & acceptance criteria

### AC1 — Groups joined by underscores, case kept, plus the extension
- **Given** a Title with at least one Group under the [Title groups](../components/title-groups.md) component, an extension that AC6 accepts (including `""`), no maximum length, and a result that isn't taken (AC3, AC4)
- **When** the Caller calls `safe_filename(title, existing=names, extension=ext)`
- **Then** it returns the Title's Groups, in their original case, joined by single underscores, followed by the extension exactly as given, so `"Café Menu: 2026!"` with `".md"` gives `"Cafe_Menu_2026.md"`

### AC2 — A taken name gets the smallest free number
- **Given** a Title whose File name under AC1, or under AC7 when a maximum length is given, matches one of the Existing names ignoring letter case (AC3) or is a Windows device name (AC4)
- **When** the Caller calls `safe_filename`
- **Then** it returns the File name made the same way with `_N` added just before the extension, where `N` is the smallest whole number from 2 up that gives a name that isn't taken
- **And** with a maximum length, the Groups are shortened again for each `N` so that the `_N` part fits (AC7)

### AC3 — A clash ignores letter case
- **Given** one of the Existing names that matches a File name except for ASCII letter case, such as `"report.md"` for `"Report.md"`
- **When** the Caller calls `safe_filename`
- **Then** that File name counts as taken

### AC4 — Windows device names count as taken
- **Given** a File name whose part before the extension is `CON`, `PRN`, `AUX`, `NUL`, `COM1` to `COM9` or `LPT1` to `LPT9`, in any letter case
- **When** the Caller calls `safe_filename`
- **Then** that File name counts as taken, so `"Con"` gives `"Con_2"`

### AC5 — No usable characters raises ValueError
- **Given** a Title with no Groups under the Title groups component, such as `""`, `"!!!"` or `"日本語"`
- **When** the Caller calls `safe_filename(title)`, with any other arguments that are valid
- **Then** it raises `ValueError` whose message is `"Title has no ASCII letters or digits to make a file name from: "` followed by `repr(title)`, so `"!!!"` gives `Title has no ASCII letters or digits to make a file name from: '!!!'`

### AC6 — An unsafe extension raises ValueError
- **Given** an extension that is not empty and is not one or more parts that each start with a dot followed by one or more ASCII letters or digits, such as `"md"`, `"."`, `".m d"` or `"/.md"`
- **When** the Caller calls `safe_filename(title, extension=ext)`
- **Then** it raises `ValueError` whose message is `"extension must be empty or like '.md': "` followed by `repr(ext)`, before the Title is checked

### AC7 — A capped File name fits in the maximum length
- **Given** a maximum length `n` of 1 or more, and a Title for which AC9 does not apply
- **When** the Caller calls `safe_filename(title, max_length=n)`
- **Then** the Title's Groups are shortened, with an underscore between them, to `n` minus the length of the extension and of any `_N` part (AC2), as the Title groups component shortens Groups
- **And** the File name returned has at most `n` characters, extension and number included

### AC8 — A maximum length below 1 raises ValueError
- **Given** any Title and a maximum length below 1, such as `0` or `-5`
- **When** the Caller calls `safe_filename(title, max_length=n)`
- **Then** it raises `ValueError` with the message `"max_length must be 1 or more"`, before anything else is checked

### AC9 — No free name in the maximum length raises ValueError
- **Given** a maximum length `n` of 1 or more, and a Title whose names under AC2 are all taken until the extension and the `_N` part leave no room in `n` characters for even one character of the Title's Groups
- **When** the Caller calls `safe_filename(title, max_length=n)`
- **Then** it raises `ValueError` whose message is `"no free file name fits in max_length: "` followed by `n`

## Decisions
- **D1 — A capability of its own, not part of 001-slugs.** Chosen over adding a separator and case option to `slugify`, because a File name keeps case, uses underscores and must avoid clashes, which are all non-goals of Slugs. *(Assumed (headless))*
- **D2 — The Caller passes the Existing names; `textkit` doesn't read the folder.** Chosen over taking a folder path, because the constitution's *Pure functions* principle forbids I/O. Existing names may be any iterable of `str`, read once. *(Assumed (headless))*
- **D3 — A clash adds `_N` before the extension, with `N` the smallest free number from 2.** Chosen over `"Report (2)"`, `"Report-2"` or counting from 1, because underscores already join Groups, so the name stays one run of safe characters, and `_2` reads as "the second one". *(Assumed (headless))*
- **D4 — Clashes ignore letter case, and Windows device names count as taken.** Chosen over exact matching or a parameter, because macOS and Windows treat `Report.md` and `report.md` as one file, and Windows can't create `CON.md`; chosen over raising for device names, because the Caller always gets a usable name. *(Assumed (headless))*
- **D5 — The extension is a separate keyword argument with its dot, checked and used as given.** Chosen over taking it inside the Title (its dot would be a separator), adding a missing dot, or cleaning it, because a fixed extension is the Caller's choice and silently changing it would hide a mistake. *(Assumed (headless))*
- **D6 — An optional maximum length covers the whole File name and raises when no free name fits.** Chosen over no limit, a fixed 255, or going over the limit, because Callers' limits differ and a name over the limit fails on disk later; whole-Group shortening follows the Title groups component so File names and Slugs shorten alike. *(Assumed (headless))*
- **D7 — The error messages mirror `slugify`'s, with "file name" in place of "slug".** Chosen over reusing the Slug message word for word, because the Caller should see which function failed. No type checks on the arguments, to match `slugify`. *(Assumed (headless))*
- **D8 — `safe_filename(title: str, *, existing: Iterable[str] = (), extension: str = "", max_length: int | None = None) -> str` in `textkit/__init__.py`.** Chosen over names like `to_filename` or a separate module, because the package is one small module and keyword-only arguments say what each value is. *(Assumed (headless))*

## Implementation

**Components used:** [Title groups](../components/title-groups.md)

- **API:** `safe_filename` in `textkit/__init__.py`, next to `slugify`, with type hints and a docstring. `Iterable` comes from `collections.abc`. Standard library only.
- **Flow:** if `max_length` is not `None` and below 1, raise `ValueError` (AC8). If `extension` doesn't match `(\.[A-Za-z0-9]+)*` in full, raise `ValueError` (AC6). Get the Groups with `_title_groups(title)`; if there are none, raise `ValueError` with the original `title` (AC5). Put `name.lower()` for each Existing name in a set. Then for `N` = 1, 2, 3…: the suffix is `""` for 1 and `f"_{N}"` otherwise; the stem is the Groups joined by `_`, or `_fit_groups(groups, "_", max_length - len(extension) - len(suffix))` when `max_length` is set, raising `ValueError` (AC9) if that room is below 1; the candidate is stem + suffix + extension. Return the first candidate whose `lower()` isn't in the set and whose stem + suffix, upper-cased, isn't a Windows device name.
- **Windows device names:** `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, as a module-level constant.
- **Risks:** a Title that already ends in a number, such as `"Report 2"`, gives `"Report_2"`, which can look like a clash number; this is expected, and a taken `"Report_2.md"` gives `"Report_2_2.md"`. Choosing a name and creating the file can race; the Caller handles that.
- **README:** `README.md` names `safe_filename` with a one-line example, and a second example with `existing`, as the constitution's definition of done requires.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC2 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC3 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC4 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC5 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC6 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC7 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC8 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
| AC9 | `tests/test_safe_filename.py` | `textkit/__init__.py` `safe_filename` |
