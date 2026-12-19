# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
`textkit.slugify` turns a Title into a Slug, such as `"Hello, World!"` into `"hello-world"`. A Caller uses it to build readable URLs or identifiers; for File names that keep case and avoid clashes, see [002-file-names](../002-file-names/spec.md). A Caller with a length limit can ask for a Slug of at most a given number of characters, and gets one that ends on a whole Group. A Title with nothing usable in it raises an error instead of giving an empty string.

## Goals
- A Caller gets the same Slug for the same Title every time, with no setup.
- `slugify` never returns an empty string.
- Callers don't need their own slug code, including code to shorten a Slug.

## Non-goals
- Making Slugs unique. Two Titles may give the same Slug, including two long Titles that differ only after the cap; the Caller handles clashes.
- A default length cap. A Slug is capped only when the Caller asks.
- Keeping letters that have no ASCII form, such as Chinese or Japanese characters.
- Choosing a separator other than a hyphen.

## User journey
1. **Caller** passes one argument, a Title such as `"Hello, World!"`, to `slugify`, and gets back one `str`, a Slug such as `"hello-world"`: the Title's Groups in lower case, joined by single hyphens → AC1
2. **Caller** passes a Title with accented letters or apostrophes, such as `"Don't Panic, Café"`, and gets plain ASCII letters in the Slug, such as `"dont-panic-cafe"` → AC1
3. **Caller** passes a long Title with a maximum length, such as `max_length=50`, and gets a Slug of at most that many characters that ends on a whole Group → AC5

**Alternatives and failures**
- The Title has no letters or digits that can be written in ASCII: the **Caller** gets a `ValueError` whose message shows that Title, catches it and asks for another Title → AC4
- The first Group of the Slug alone is longer than the maximum length: the **Caller** gets that Group cut to the maximum length → AC5
- The **Caller** passes a maximum length below 1: they get a `ValueError` → AC7

## Requirements & acceptance criteria

### AC1 — Lowercase Groups joined by single hyphens
- **Given** a Title with at least one Group under the [Title groups](../components/title-groups.md) component
- **When** the Caller calls `slugify(title)`
- **Then** it returns the Title's Groups, in lower case, joined by single hyphens, so `"Café Déjà Vu"` gives `"cafe-deja-vu"`

### AC4 — No usable characters raises ValueError
- **Given** a Title with no Groups under the Title groups component, such as `""`, `"   "`, `"!!!"` or `"日本語"`
- **When** the Caller calls `slugify(title)`, or `slugify(title, max_length=n)` with `n` of 1 or more
- **Then** it raises `ValueError` whose message is `"Title has no ASCII letters or digits to make a slug from: "` followed by `repr(title)`, the Title as given, so `"!!!"` gives `Title has no ASCII letters or digits to make a slug from: '!!!'` and `""` gives `Title has no ASCII letters or digits to make a slug from: ''`

### AC5 — A capped Slug is shortened at whole Groups
- **Given** a Title with at least one Group and a maximum length `n` of 1 or more
- **When** the Caller calls `slugify(title, max_length=n)`
- **Then** it returns the Title's Groups, in lower case, shortened to `n` characters with a hyphen between them, as the Title groups component shortens Groups

### AC7 — A maximum length below 1 raises ValueError
- **Given** any Title and a maximum length below 1, such as `0` or `-5`
- **When** the Caller calls `slugify(title, max_length=n)`
- **Then** it raises `ValueError` with the message `"max_length must be 1 or more"`, before the Title is checked

## Decisions
- **D2 — Raise `ValueError` for a Title with no ASCII letters or digits.** Chosen over returning `""` or a stand-in such as `"untitled"`, because an empty or made-up result breaks URLs quietly further down. *(Assumed (headless))*
- **D4 — A length cap only when the Caller asks, at a maximum length the Caller chooses; a maximum below 1 raises `ValueError`.** Chosen over always capping at 50, because that would change the Slugs Callers get today, which the constitution's *Backwards compatible* principle forbids; over a hidden default such as 50, because Callers' limits differ; and over treating a maximum below 1 as "no cap", because that hides a Caller's mistake. *(Assumed (headless))*
- **D5 — No type check on the Title or the maximum length.** Chosen over raising an explicit `TypeError` for a non-`str` Title or a non-`int` maximum length, to match `word_count`; Python's own error is enough. *(Assumed (headless))*
- **D6 — Hyphen as the only separator, with no parameter.** Chosen over a `separator` parameter because hyphens are the common URL choice and a parameter can be added alongside later. *(Assumed (headless))*
- **D7 — `slugify(title: str, *, max_length: int | None = None) -> str` in `textkit/__init__.py`.** Chosen over a separate `textkit/slug.py` module or names like `to_slug`, because the package is one small module and `slugify` is the name developers look for; and over a positional `max_length`, because `slugify(title, 50)` doesn't say what 50 is. *(Assumed (headless))*

## Implementation

**Components used:** [Title groups](../components/title-groups.md)

- **API:** `slugify(title: str, *, max_length: int | None = None) -> str` in `textkit/__init__.py`, with type hints and a docstring, next to `word_count`. Standard library only.
- **Flow:** if `max_length` is not `None` and below 1, raise `ValueError`; get the Groups with `_title_groups(title)`; if there are none, raise `ValueError` with the original `title` in its message; lower-case each Group; join them with `-`, or with `_fit_groups(groups, "-", max_length)` when `max_length` is set.
- **README:** `README.md` names `slugify` with a one-line example, and a second example with `max_length`, as the constitution's definition of done requires.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
| AC7 | `tests/test_slugify.py` | `textkit/__init__.py` `slugify` |
