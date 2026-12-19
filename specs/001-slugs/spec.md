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
- **Given** a **Title** with at least one **Title word**
- **When** the **Caller** calls `slugify` with it
- **Then** the result is its **Title words**, as [Title folding](../components/title-folding.md) G1 gives them, lowercased and joined by single hyphens, cut as AC4 says

### AC2 — Accents are folded
- **Given** a **Title** with letters that carry accents, such as `é` or `Ü`, or other non-ASCII characters, such as `日`, `ß`, `ﬁ` or `²`
- **When** the **Caller** calls `slugify` with it
- **Then** they count as [Title folding](../components/title-folding.md) G1 says, and the folded letters are lowercased (`"Café"` gives `"cafe"`)

### AC3 — Nothing to keep is an error
- **Given** a **Title** with no ASCII letters or digits once accents are removed, such as an empty, whitespace-only or punctuation-only **Title**
- **When** the **Caller** calls `slugify` with it
- **Then** `slugify` raises the `ValueError` that [Title folding](../components/title-folding.md) G2 describes

### AC4 — A Slug is at most 50 characters
- **Given** a **Title** whose lowercased **Title words**, joined by hyphens, give more than 50 characters
- **When** the **Caller** calls `slugify` with it
- **Then** the result is cut to 50 characters as [Title folding](../components/title-folding.md) G3 says, with a hyphen as the joiner

## Decisions
- The rules for accents, separators, the error and the cut are decisions of [Title folding](../components/title-folding.md) (D1–D4).
- **D4 — A fixed limit of 50 characters.** Chosen over no limit, because **Callers** put **Slugs** in URL paths, file names and fixed-size columns, and over an optional `max_length` parameter, because one fixed rule is easier to predict and a parameter can come as its own change. Length is counted in characters; a **Slug** is ASCII, so this equals bytes.

## Implementation

**Components used:** [Title folding](../components/title-folding.md) (G1, G2, G3)

- `slugify(title: str) -> str` lives in `textkit/slug.py` and is exported from `textkit/__init__.py`, with type hints and a docstring. `README.md` lists it with a one-line description.
- Flow: get the **Title words** with `title_words` (AC1, AC2, AC3), lowercase each, then `join_within(words, "-", MAX_SLUG_LENGTH)` with the module constant `MAX_SLUG_LENGTH = 50` (AC4, D4).
- Standard library only; no I/O and no global state.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC2 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC3 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
| AC4 | `tests/test_slugify.py` | `textkit/slug.py` `slugify` |
