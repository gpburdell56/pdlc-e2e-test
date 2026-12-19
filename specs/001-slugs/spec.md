# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Summary
`textkit.slugify` turns a Title into a Slug, so a Caller can build URLs from human-written titles without code of its own. The Slug is at most 50 characters by default and is cut between Slug parts; a first Slug part longer than the limit is cut at the limit. A Title that can't make a Slug raises an error instead of returning an empty string.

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
- **Given** a Title that holds at least one ASCII letter or digit
- **When** the Caller calls `textkit.slugify(title)`
- **Then** it returns a Slug: the Title's ASCII letters and digits in lowercase, with every run of other characters between them replaced by a single hyphen and none at the start or end. If that Slug is longer than the limit, `slugify` cuts it as AC5 says.

### AC2 — Accented letters lose their accents
- **Given** a Title with characters outside ASCII
- **When** the Caller calls `slugify(title)`
- **Then** each character that has a plain ASCII form (`é` → `e`, `ﬁ` → `fi`, `²` → `2`) is replaced by that form, and every other non-ASCII character separates words like punctuation does (`"a日b"` → `"a-b"`).

### AC3 — A Title with no usable characters is rejected
- **Given** a Title that would give an empty Slug, because it holds no ASCII letter or digit once characters are replaced by their plain ASCII form
- **When** the Caller calls `slugify(title)`
- **Then** it raises ValueError with a message that says the Title has no letters or digits that can make a Slug, and shows the whole Title as given, as Python's `repr` writes it (so `''` and `'   '` are visible).

### AC4 — Input that isn't a str is rejected
- **Given** a value that isn't a `str`
- **When** the Caller calls `slugify(value)`
- **Then** it raises TypeError with a message that names the type it got.

### AC5 — A long Slug is cut on a Slug part boundary
- **Given** a Title, and a limit: `max_length`, 50 by default, or an `int` `n` of 1 or more that the Caller passes
- **When** the Caller calls `slugify(title)` or `slugify(title, max_length=n)`
- **Then** a Slug, built as AC1 and AC2 say, that is no longer than the limit comes back whole. A longer one is cut to as many leading Slug parts, joined by hyphens, as fit within the limit. If the first Slug part alone is longer than the limit, it returns the first `max_length` characters of that Slug part.

### AC6 — The Caller can turn the limit off
- **Given** a Title
- **When** the Caller calls `slugify(title, max_length=None)`
- **Then** there is no limit and the whole Slug comes back.

### AC7 — A bad limit is rejected
- **Given** a `max_length` that isn't an `int` or `None` (a `bool` counts as not an `int`), or an `int` below 1
- **When** the Caller calls `slugify(title, max_length=value)`
- **Then** it raises TypeError with a message that names the type it got, or ValueError with a message that says `max_length` must be at least 1.

## Decisions
- **D1 — Replace each character with its plain ASCII form, and treat characters with no such form as separators.** A plain ASCII form is what Unicode compatibility decomposition gives once accent marks are removed (`é` → `e`, `²` → `2`). Chosen over keeping Unicode letters in the Slug, dropping every non-ASCII character, or dropping characters with no ASCII form, because it gives readable, URL-safe Slugs for most Latin-script Titles and never joins two words into one (`"a日b"` gives `"a-b"`, not `"ab"`).
- **D2 — Raise ValueError whenever the Slug would be empty.** Chosen over returning `""` or a fallback such as `"untitled"` because an empty or made-up Slug becomes a broken or clashing URL without anyone noticing.
- **D3 — Every character that isn't an ASCII letter or digit separates words, apostrophes included** (`"Don't Panic"` → `"don-t-panic"`). Chosen over removing apostrophes because one rule is simpler to predict and test.
- **D4 — Limit the Slug to 50 characters by default, with a `max_length` keyword the Caller can set to another `int`, or to `None` for no limit.** Chosen over no limit, a fixed limit of 50, or a limit the Caller must turn on, because long Slugs make URLs hard to read and overflow storage, and a naive cut by each Caller splits words or leaves a trailing hyphen.
- **D5 — Raise TypeError for input that isn't a `str`.** Chosen over Python's default errors because those differ by type (`None` gives an AttributeError) and don't say what was wrong.
- **D6 — The name is `slugify`, in its own module `textkit/slug.py`.** Chosen over another name or adding the code to `textkit/__init__.py` because `slugify` is the name Python developers expect, and one module per capability keeps the package easy to read.
- **D7 — Cut on a Slug part boundary, and cut a first Slug part that is longer than the limit at the limit.** Chosen over cutting on a Word of the Title (`"Don't"` is one Word but two Slug parts), returning a too-long first Slug part whole, or raising ValueError. The Caller sees Slug parts. Keeping the Slug within the limit protects URLs and storage, so it matters more than keeping a Slug part whole.
- **D8 — Raise TypeError for a `max_length` that isn't an `int` or `None`, `bool` included, and ValueError for one below 1.** Chosen over clamping bad values to 1 or treating 0 as no limit, because a silent fallback hides the Caller's mistake, and `None` already means no limit.

## Implementation

**Components used:** none

- `textkit/slug.py` defines `slugify(title: str, max_length: int | None = 50) -> str`, with type hints and a docstring. `textkit/__init__.py` imports and exports it next to `word_count`.
- Steps, standard library only:
  1. If `title` isn't a `str`, raise `TypeError`. Then check `max_length` (D8): if it is not `None` and `type(max_length) is not int`, raise `TypeError` naming its type; if it is below 1, raise `ValueError`. `type(...) is int` rather than `isinstance` rejects `True` and `False`.
  2. `unicodedata.normalize("NFKD", title)` gives each character's compatibility decomposition (`é` → `e` plus an accent mark, `ﬁ` → `fi`, `²` → `2`). Remove the accent marks: the characters for which `unicodedata.combining(c)` is non-zero.
  3. Lowercase the result, then split it with `re.split(r"[^a-z0-9]+", ...)` and join the non-empty parts with `"-"`. Any non-ASCII character left after step 2 matches `[^a-z0-9]`, so it separates words (D1): `"a日b"` gives `"a-b"`, `"日本語 x"` gives `"x"`.
  4. If the result is empty, raise `ValueError`, with `{title!r}` in the message: the `title` argument, not the text after steps 2 and 3.
  5. If `max_length` is not `None` and the Slug is longer than it, cut it (AC5, D7): starting from the first Slug part, keep each next one while the joined length stays within `max_length`. If not even the first Slug part fits, return its first `max_length` characters. Every Slug part is ASCII, so the length counts the Slug's characters, not the Title's.
- Don't use `.encode("ascii", "ignore")` in step 2: it removes characters with no ASCII form before step 3 sees them, which joins words (`"a日b"` → `"ab"`) and breaks D1.
- `README.md` mentions `slugify`, its 50-character default limit and `max_length` (constitution: Definition of done, additions).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/slug.py` `slugify`; `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC5 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC6 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC7 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
