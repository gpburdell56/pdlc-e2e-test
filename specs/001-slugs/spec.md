# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Summary
`textkit.slugify` turns a Title into a Slug, so a Caller can build URLs from human-written titles without code of its own. The Slug is at most 50 characters by default, cut as ASCII parts says. A Title that can't make a Slug raises an error instead of returning an empty string.

## Goals
- A Caller gets the same Slug for the same Title every time.
- A Title that can't make a Slug fails loudly, never with an empty or broken URL.
- A Slug fits in URLs and storage: it is at most 50 characters unless the Caller chooses another limit, and the Caller never has to cut it.

## Non-goals
- Making Slugs unique. The function does no I/O, so the Caller handles two Titles that give the same Slug.
- Keeping non-ASCII letters in the Slug.

## User journey
1. **Caller** imports `slugify` from `textkit`, passes it a Title as a `str`, and gets back that Title's Slug as a `str`. → AC1
2. **Caller** passes a Title, such as `"  Hello, World!  "`, and gets back the Slug `"hello-world"`. → AC1
3. **Caller** passes a Title with accented letters, such as `"Crème Brûlée"`, and gets back `"creme-brulee"`. → AC2
4. **Caller** passes a long Title and gets back a Slug of at most 50 characters, cut between Slug parts. → AC5
5. **Caller** uses the Slug in a URL.

**Alternatives and failures**
- The first Slug part alone is longer than the limit (a 60-letter word): the Caller gets that Slug part cut at the limit. → AC5
- The Caller passes `max_length=20` for a shorter Slug (→ AC5), or `max_length=None` for no limit (→ AC6).
- The Caller passes a `max_length` that isn't an `int` or `None`, or is below 1: the Caller gets a TypeError or a ValueError. → AC7
- The Title has nothing that can go in a Slug (`""`, `"!!!"`, `"日本語"`): the Caller gets a ValueError whose message shows that Title. → AC3
- The Caller passes something that isn't a `str` (`None`, `b"abc"`): the Caller gets a TypeError. → AC4

## Requirements & acceptance criteria

### AC1 — Title becomes a Slug
- **Given** a Title that gives at least one run under ASCII parts G1
- **When** the Caller calls `textkit.slugify(title)`
- **Then** it returns a Slug: the Title's runs under ASCII parts G1, in lowercase, joined by single hyphens. If that Slug is longer than the limit, `slugify` cuts it as AC5 says.

### AC2 — Accented letters lose their accents
- **Given** a Title with characters outside ASCII
- **When** the Caller calls `slugify(title)`
- **Then** each character counts as its Plain ASCII form, and a character with no Plain ASCII form separates Slug parts, as ASCII parts G1 says: `"Crème Brûlée"` gives `"creme-brulee"` and `"a日b"` gives `"a-b"`.

### AC3 — A Title with no usable characters is rejected
- **Given** a Title that gives no run under ASCII parts G1
- **When** the Caller calls `slugify(title)`
- **Then** it raises ValueError with a message that says the Title has no letters or digits that can make a Slug, and shows the whole Title as given, as Python's `repr` writes it (so `''` and `'   '` are visible).

### AC4 — Input that isn't a str is rejected
- **Given** a value that isn't a `str`
- **When** the Caller calls `slugify(value)`
- **Then** it raises TypeError with a message that names the type it got.

### AC5 — A long Slug is cut on a Slug part boundary
- **Given** a Title, and a limit: `max_length`, 50 by default, or an `int` `n` of 1 or more that the Caller passes
- **When** the Caller calls `slugify(title)` or `slugify(title, max_length=n)`
- **Then** the Slug, built as AC1 and AC2 say, is cut as ASCII parts G2 says, with the hyphen as separator and that limit.

### AC6 — The Caller can turn the limit off
- **Given** a Title
- **When** the Caller calls `slugify(title, max_length=None)`
- **Then** there is no limit and the whole Slug comes back.

### AC7 — A bad limit is rejected
- **Given** a `max_length`
- **When** the Caller calls `slugify(title, max_length=value)`
- **Then** it is checked as ASCII parts G3 says, with the minimum 1.

## Decisions
- **D1 — Build the Slug from the Title's runs under ASCII parts, and cut it with ASCII parts.** Chosen over rules of its own because File names follow the same character and cutting rules, so a Title is cleaned and shortened the same way everywhere. The reasons for those rules are in the component's decisions.
- **D2 — Raise ValueError whenever the Slug would be empty.** Chosen over returning `""` or a fallback such as `"untitled"` because an empty or made-up Slug becomes a broken or clashing URL without anyone noticing.
- **D4 — Limit the Slug to 50 characters by default, with a `max_length` keyword the Caller can set to another `int`, or to `None` for no limit.** Chosen over no limit, a fixed limit of 50, or a limit the Caller must turn on, because long Slugs make URLs hard to read and overflow storage, and a naive cut by each Caller splits words or leaves a trailing hyphen.
- **D5 — Raise TypeError for input that isn't a `str`.** Chosen over Python's default errors because those differ by type (`None` gives an AttributeError) and don't say what was wrong.
- **D6 — The name is `slugify`, in its own module `textkit/slug.py`.** Chosen over another name or adding the code to `textkit/__init__.py` because `slugify` is the name Python developers expect, and one module per capability keeps the package easy to read.
- **D8 — Reject a bad `max_length` with an error, and set the minimum to 1.** Chosen over clamping bad values to 1 or treating 0 as no limit, because a silent fallback hides the Caller's mistake, and `None` already means no limit.

## Implementation

**Components used:** [ASCII parts](../components/ascii-parts.md)

- `textkit/slug.py` defines `slugify(title: str, max_length: int | None = 50) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `word_count`.
- Steps, standard library only:
  1. If `title` isn't a `str`, raise `TypeError`. Then `check_max_length(max_length, 1)` from `textkit/_ascii_parts.py` (AC7).
  2. `parts = [part.lower() for part in ascii_parts(title)]`.
  3. If `parts` is empty, raise `ValueError`, with `{title!r}` in the message: the `title` argument, not its Plain ASCII form (AC3).
  4. Return `fit_parts(parts, "-", max_length)` (AC5, AC6).
- `tests/test_slugify.py` proves every criterion through `slugify` itself, so it doesn't depend on how ASCII parts is built.
- `README.md` mentions `slugify`, its 50-character default limit and `max_length` (constitution: Definition of done, additions).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/_ascii_parts.py`; `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/_ascii_parts.py` |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/_ascii_parts.py` |
| AC4 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/_ascii_parts.py` |
| AC6 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC7 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/_ascii_parts.py` |
