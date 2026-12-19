# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits in `specs/constitution.md`.

## Summary
A *Library user* turns a *Title* into a *Slug* with one call to `slugify`. The same *Title* always gives the same *Slug*. A *Title* with nothing usable in it raises an error instead of giving an empty *Slug*.

## Goals
- One predictable, tested way to make a *Slug* from a *Title*.
- Every *Slug* uses only lowercase ASCII letters, digits and single hyphens, and is never empty.
- A *Title* that can't make a *Slug* fails loudly.

## Non-goals
- Making a *Slug* unique among existing ones (for example `hello-world-2`).
- Cutting a *Slug* to a maximum length.
- Spelling out letters from other scripts in ASCII (for example `Ж` → `zh`).

## User journey
1. **Library user** calls `slugify` with a *Title*, such as `"Café: Hello, World!"`. → AC1, AC2
2. **Library user** gets back the *Slug* `cafe-hello-world` and uses it in a URL. → AC1

**Alternatives and failures**
- The *Title* has letters with no ASCII form, such as `"Tokyo 日本 2026"`: the **Library user** gets `tokyo-2026`. → AC3
- The *Title* has no letters or digits that can appear in a *Slug*, such as `""`, `"!!!"` or `"日本"`: the **Library user** gets a `ValueError` and picks their own fallback, such as an id. → AC4
- The **Library user** passes something that is not a string, such as `None` or `123`: they get a `TypeError`. → AC5

## Requirements & acceptance criteria

### AC1 — Runs of letters and digits joined by single hyphens
- **Given** a *Title* that has at least one ASCII letter or digit after AC2
- **When** the **Library user** calls `slugify(title)`
- **Then** the result holds each run of ASCII letters and digits, after AC2, lowercased, in order, joined by single hyphens
- **And** every other character (spaces, punctuation, apostrophes, underscores, slashes) only separates runs, so the result never starts or ends with a hyphen and never has two hyphens in a row
- **And** the result is never shortened, however long the *Title* is

### AC2 — Letters and digits with an ASCII equivalent become ASCII
- **Given** a *Title* with letters or digits that have an ASCII equivalent: accented letters such as `é`, `ñ` or `Ü`, and other forms such as `ß`, `ﬁ` or full-width `２`
- **When** the **Library user** calls `slugify(title)`
- **Then** each such character appears in the *Slug* as its lowercase ASCII equivalent, so `"Café Über"` gives `cafe-uber`, `"Straße"` gives `strasse` and `"２０２６"` gives `2026`

### AC3 — Letters with no ASCII form separate runs
- **Given** a *Title* with letters or digits that have no ASCII form, such as `日本` or `Ж`, and at least one ASCII letter or digit
- **When** the **Library user** calls `slugify(title)`
- **Then** those characters act as separators, so `"a日本b"` gives `a-b`

### AC4 — A Title with nothing usable raises ValueError
- **Given** a *Title* with no letters or digits that can appear in a *Slug* after AC2, such as `""`, `"   "`, `"!!!"` or `"日本"`
- **When** the **Library user** calls `slugify(title)`
- **Then** it raises `ValueError` with the message `title has no letters or digits that can appear in a slug`

### AC5 — Input that is not a string raises TypeError
- **Given** a value that is not a `str`, such as `None`, `123` or `b"bytes"`
- **When** the **Library user** calls `slugify(value)`
- **Then** it raises `TypeError` with a message that names the type it got, such as `title must be a str, not int`

## Decisions
- **D1 — Letters outside ASCII: use the ASCII equivalent where Unicode defines one (accents dropped, `ß` → `ss`), treat the rest as separators.** Chosen over keeping Unicode letters in the *Slug* (not URL-safe without encoding) and spelling out every script in ASCII (needs a dependency, which the constitution rules out). *(Assumed (headless))*
- **D2 — Every character that is not an ASCII letter or digit is a separator, apostrophes included** (`"Don't stop"` → `don-t-stop`). Chosen over dropping apostrophes so words stay whole, because one rule for all punctuation is simpler and predictable. *(Assumed (headless))*
- **D3 — No length cap.** Chosen over an optional `max_length` argument, because no caller needs it yet; a cap can come as its own change. *(Assumed (headless))*
- **D4 — A *Title* with nothing usable raises `ValueError`.** Chosen over returning `""` or a stand-in like `untitled`, because an empty or shared *Slug* breaks URLs or makes them collide without anyone noticing. *(Assumed (headless))*
- **D5 — Input that is not a `str` raises `TypeError`.** Chosen over relying on type hints alone, because it matches Python built-ins and gives a clear message instead of an `AttributeError` from deep inside. *(Assumed (headless))*
- **D6 — No de-duplication.** Chosen over adding a suffix such as `-2` for clashes, because public functions are pure (constitution) and can't see existing *Slugs*; the *Library user* handles clashes. *(Assumed (headless))*
- **D7 — `slugify(title: str) -> str` in `textkit/__init__.py`.** Chosen over a separate module, because `word_count` lives there and one more small function doesn't need its own file. *(Assumed (headless))*

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py` next to `word_count`, with type hints and a docstring (constitution). It uses only the standard library (`unicodedata`, `re`):

1. If `title` is not an instance of `str`, raise `TypeError(f"title must be a str, not {type(title).__name__}")` (AC5).
2. `casefold()` the title (so `ß` becomes `ss`), normalise it with `unicodedata.normalize("NFKD", ...)`, then drop characters where `unicodedata.combining(ch)` is non-zero (AC2).
3. Find runs with `re.findall(r"[a-z0-9]+", ...)`; every other character, including letters with no ASCII form, separates runs (AC1, AC3).
4. If there are no runs, raise `ValueError("title has no letters or digits that can appear in a slug")` (AC4); otherwise return `"-".join(runs)` (AC1).

`README.md` gets a short entry for `slugify` (constitution: definition of done).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` `SlugRunsTest` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` `AccentFoldingTest` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` `NonAsciiSeparatorTest` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` `EmptySlugTest` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` `NonStringTest` | `textkit/__init__.py` `slugify` |
