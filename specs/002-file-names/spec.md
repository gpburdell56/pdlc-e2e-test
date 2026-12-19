# Capability 002: File names

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
textkit turns a **Title** into a **File name** that is safe on common file systems, keeps the **Title**'s case and doesn't clash with any **Existing name** the **Caller** passes, even ignoring case. The **Caller** lists the folder itself; textkit does no I/O. The same **Title**, **Existing names** and **Extension** always give the same **File name**.

## Goals
- One predictable rule for accents and symbols, the same as for a **Slug**, with case kept and underscores as the joiner (`"Café Menü!"` gives `"Cafe_Menu"`).
- A **File name** that never matches an **Existing name**, ignoring case.
- A **File name** short enough for any common file system: at most 50 characters before the **Extension**.

## Non-goals
- Reading the folder or writing the file; the **Caller** does that.
- Windows reserved names such as `CON`, `NUL` or `COM1`.
- An **Extension** with more than one part, such as `tar.gz`.
- A maximum length the **Caller** chooses.

## User journey
1. The **Caller** passes a **Title**, such as `"Q3 Report"`, to `safe_file_name`, and gets back its **File name**: `"Q3_Report"`. → AC1
2. The **Caller** passes an **Extension**, such as `".pdf"` or `"pdf"`, and gets `"Q3_Report.pdf"`. → AC2
3. The **Caller** lists the names in the target folder and passes them as **Existing names**. One of them is `"q3_report.PDF"`, so the **Caller** gets `"Q3_Report_2.pdf"`. → AC4
4. The **Caller** saves the file under that name.
5. The **Caller** passes a long **Title** and gets a **File name** of at most 50 characters before the **Extension**, suffix included, that ends with a whole **Title word**. → AC1, AC5

**Alternatives and failures**
- The **Title** has no ASCII letters or digits once accents are removed (`""`, `"!?"`, `"日本"`): the **Caller** gets a `ValueError` that shows the **Title**, and can choose a fallback. → AC6
- The **Extension** has characters other than ASCII letters and digits after an optional leading dot (`"tar.gz"`, `"."`, `"p df"`): the **Caller** gets a `ValueError` that shows the **Extension**. → AC3
- The base name and several suffixed names are already taken: the **Caller** gets the lowest free suffix. → AC4

## Requirements & acceptance criteria

### AC1 — File name rule
- **Given** a **Title** with at least one **Title word**, no **Extension**, and no **Existing name** that matches the result ignoring case
- **When** the **Caller** calls `safe_file_name` with it
- **Then** the result is its **Title words**, as [Title folding](../components/title-folding.md) G1 gives them, joined by single underscores and cut to at most 50 characters as G3 says

### AC2 — Extension
- **Given** an **Extension** of one or more ASCII letters and digits, with or without one leading dot
- **When** the **Caller** calls `safe_file_name` with it
- **Then** the result ends with a dot and the **Extension** as given, without its leading dot and with its case kept; the **Extension** does not count toward the 50 characters

### AC3 — A bad Extension is an error
- **Given** an **Extension** that is not empty and is not one or more ASCII letters and digits after an optional leading dot
- **When** the **Caller** calls `safe_file_name` with it
- **Then** `safe_file_name` raises `ValueError` with a message that says the **Extension** must be ASCII letters and digits and shows it as Python's `repr` writes it

### AC4 — A taken name gets the lowest free suffix
- **Given** **Existing names** that include the **File name** AC1 and AC2 give, compared ignoring case
- **When** the **Caller** calls `safe_file_name`
- **Then** the result has `_N` added before the **Extension**, where N is the lowest number from 2 upward whose result matches no **Existing name**, ignoring case; **Existing names** with another **Extension** or none do not clash

### AC5 — The suffix fits in the limit
- **Given** a **Title** whose **File name** needs a suffix (AC4)
- **When** the **Caller** calls `safe_file_name`
- **Then** the part before the **Extension**, suffix included, is at most 50 characters: the **Title words** are cut as [Title folding](../components/title-folding.md) G3 says to 50 characters minus the length of the suffix

### AC6 — Nothing to keep is an error
- **Given** a **Title** with no ASCII letters or digits once accents are removed
- **When** the **Caller** calls `safe_file_name` with it
- **Then** `safe_file_name` raises the `ValueError` that [Title folding](../components/title-folding.md) G2 describes

## Decisions
- **D1 — A capability of its own, not part of 001 Slugs.** Chosen over widening 001, because the case rule, the joiner, the **Extension** and the clash check all differ from a **Slug**.
- **D2 — Case kept, words joined by underscores.** Chosen over the lowercase, hyphen-joined **Slug** form, because people expect to see a **Title**'s case in a file name.
- **D3 — Clashes ignore case, comparing the whole name with its Extension.** Chosen over an exact match, because macOS and Windows treat names that differ only in case as the same file.
- **D4 — Suffixes `_2`, `_3`, …, lowest free number, before the Extension.** Chosen over starting at `_1`, because the first copy is the second file, and over `(2)` as desktop file managers write it, because parentheses break the letters, digits and underscores rule.
- **D5 — The Extension is a separate optional parameter, ASCII letters and digits only, with or without a leading dot; anything else is a `ValueError`.** Chosen over taking it from the **Title**, because a **Title** such as `"v1.2 notes"` has dots that aren't an **Extension**, and over cleaning a bad **Extension** silently, because the **Caller** chose it and should see the mistake.
- **D6 — At most 50 characters before the Extension, suffix included, cut as [Title folding](../components/title-folding.md) G3 says.** Chosen over 255 bytes, the common file-system maximum, because 50 matches a **Slug** and leaves room for the folder path, and over no limit, because long **Titles** would give names some systems refuse.

## Implementation

**Components used:** [Title folding](../components/title-folding.md) (G1, G2, G3)

- `safe_file_name(title: str, existing_names: Iterable[str] = (), extension: str = "") -> str` lives in `textkit/file_name.py` and is exported from `textkit/__init__.py`, with type hints and a docstring. `README.md` lists it with a one-line description.
- Flow: check the **Extension** first with `re.fullmatch(r"\.?[A-Za-z0-9]+", extension)` unless it is empty; on failure raise `ValueError(f"extension must be ASCII letters and digits: {extension!r}")` (AC3). Get the **Title words** with `title_words` (AC6). Build the set of `name.casefold()` for every **Existing name** once. For suffix `""`, then `"_2"`, `"_3"`, …: base is `join_within(words, "_", MAX_FILE_NAME_LENGTH - len(suffix))`, candidate is `base + suffix` plus `"." + extension.lstrip(".")` when there is an **Extension**; return the first candidate whose `casefold()` is not in the set (AC1, AC2, AC4, AC5). The loop ends within one more suffix than there are distinct **Existing names**.
- Module constant `MAX_FILE_NAME_LENGTH = 50`.
- Risk: `casefold()` can treat more names as the same than a file system does (`"Strasse"` and `"straße"`). That only adds a suffix that wasn't needed; it never gives a name that clashes (D3).
- Standard library only (`re`, `collections.abc` for `Iterable`); no I/O and no global state.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
| AC2 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
| AC3 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
| AC4 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
| AC5 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
| AC6 | `tests/test_safe_file_name.py` | `textkit/file_name.py` `safe_file_name` |
