# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
textkit turns a **Title** into a **Slug** of at most 50 characters that a **Caller** can put in a URL path, a file name, an anchor or a fixed-size database column. A long **Slug** is cut after its last whole **Slug word** that fits. The same **Title** always gives the same **Slug**. A **Title** that can't give a usable **Slug** raises an error instead of giving an empty string.

## Goals
- One predictable rule for punctuation, repeated spaces, accents and hyphens at either end.
- A **Slug** short enough for URL paths, file names and fixed-size columns, cut between **Slug words** so it still reads well.
- A loud failure for a **Title** with nothing to keep, so no broken URL is built from it.

## Non-goals
- A maximum length the **Caller** chooses.
- Keeping letters that have no ASCII form, such as Japanese or Greek letters.
- Checking that the **Title** is a string; the type hints say it is.

## User journey
1. The **Caller** passes one string, the **Title**, such as `"Hello, World!"`, to `slugify`, and gets back one string, its **Slug**: `"hello-world"`. → AC1
2. The **Caller** uses the **Slug** in a URL. → AC1
3. The **Caller** passes a **Title** with accented letters, such as `"Café"`, and gets `"cafe"`. → AC2
4. The **Caller** passes a long **Title**, such as a full article heading, and gets a **Slug** of at most 50 characters that ends with a whole **Slug word**. → AC4

**Alternatives and failures**
- The **Title** has no ASCII letters or digits once accents are removed (`""`, `"   "`, `"!?"`, `"日本"`): the **Caller** gets a `ValueError` whose message shows the **Title**, and can choose a fallback. → AC3
- The first **Slug word** alone is longer than 50 characters: the **Caller** gets its first 50 characters. → AC4

## Requirements & acceptance criteria

### AC1 — Slug rule
- **Given** a **Title** that has at least one ASCII letter or digit once accents are removed (AC2)
- **When** the **Caller** calls `slugify` with it
- **Then** the result is those ASCII letters, lowercased, and digits, in order; each run of other characters between two of them becomes one hyphen, and the result has no hyphen at the start or end; a result longer than 50 characters is cut as AC4 says

### AC2 — Accents are folded
- **Given** a **Title** with letters that carry accents, such as `é` or `Ü`, or other non-ASCII characters, such as `日`, `ß`, `ﬁ` or `²`
- **When** the **Caller** calls `slugify` with it
- **Then** each accented letter counts as its letter without the accent (`"Café"` gives `"cafe"`), and each other non-ASCII character counts as a separator, like punctuation

### AC3 — Nothing to keep is an error
- **Given** a **Title** with no ASCII letters or digits once accents are removed, such as an empty, whitespace-only or punctuation-only **Title**
- **When** the **Caller** calls `slugify` with it
- **Then** `slugify` raises `ValueError` with a message that says the **Title** has no ASCII letters or digits and shows the whole **Title** as given, in quotes, as Python's `repr` writes it

### AC4 — A Slug is at most 50 characters
- **Given** a **Title** for which the AC1 rule, before any cut, gives more than 50 characters
- **When** the **Caller** calls `slugify` with it
- **Then** the result is the longest run of its leading **Slug words**, joined by hyphens, that fits in 50 characters, with no hyphen at the end; if the first **Slug word** alone is longer than 50 characters, the result is its first 50 characters

## Decisions
- **D1 — Fold accents, treat other non-ASCII characters as separators.** Chosen over keeping all Unicode letters and digits, and over dropping all non-ASCII without folding, because URL slugs are conventionally ASCII and folding keeps common Latin titles readable. Only accents fold: compatibility forms such as `ﬁ`, `²` or fullwidth `Ａ` are separators, chosen over folding them too (Unicode NFKD) because the narrower rule is easier to predict.
- **D2 — Every character that isn't an ASCII letter or digit is a separator, apostrophes included.** Chosen over dropping apostrophes (`"dont-stop"`) because one rule for all such characters is easier to predict.
- **D3 — Raise `ValueError` when nothing is left.** Chosen over returning an empty string or a placeholder such as `"untitled"` because an empty **Slug** builds a broken URL silently, and the **Caller** knows best what fallback fits.
- **D4 — A fixed limit of 50 characters, cut after the last whole Slug word.** Chosen over no limit, because **Callers** put **Slugs** in URL paths, file names and fixed-size columns; over an optional `max_length` parameter, because one fixed rule is easier to predict and a parameter can come as its own change; and over a hard cut at 50 characters, because a **Slug** that ends mid-word (`"how-to-configure-the-netw"`) reads badly. Length is counted in characters; a **Slug** is ASCII, so this equals bytes.
- **D5 — A first Slug word longer than 50 characters is cut at 50 characters.** Chosen over returning the whole word and over raising `ValueError`, because **Callers** rely on the limit for column sizes and file names, and such a **Title** can still give a usable **Slug**.

## Implementation

**Components used:** none

- `slugify(title: str) -> str` lives in `textkit/slug.py` and is exported from `textkit/__init__.py`, with type hints and a docstring. `README.md` lists it with a one-line description.
- Flow: decompose the **Title** with `unicodedata.normalize("NFD", title)` (not NFKD, see D1), drop combining marks (`unicodedata.combining(ch)` is non-zero), lowercase, replace each run of characters outside `[a-z0-9]` with one hyphen (`re.sub`), then strip hyphens at both ends. If the result is empty, raise `ValueError(f"title has no ASCII letters or digits: {title!r}")`, quoting the original `title`, not the decomposed or lowercased one (AC3). The quotes show an empty or whitespace-only **Title** plainly. If it is longer than 50 characters (a module constant such as `MAX_SLUG_LENGTH = 50`), take its first 51 characters and cut at the last hyphen in them (AC4); if there is none, take the first 50 characters (D5). Looking at 51 characters keeps a **Slug word** that ends exactly at character 50.
- Risk: encoding to ASCII with `errors="ignore"` would drop letters with no ASCII form instead of treating them as separators, so `"a日b"` would give `"ab"` instead of `"a-b"` (AC2). The flow above avoids this because the `re.sub` step turns every remaining non-ASCII character into a separator.
- Standard library only (`unicodedata`, `re`); no I/O and no global state.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
