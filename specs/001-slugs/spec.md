# Capability 001: Slugs

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks, open problems and the record of changes are in the issue tracker (label `spec:001-slugs`); history is in git. `/build` always works from the current version. Keep within the Spec limits in `specs/constitution.md`.

## Summary
A *Library user* turns a *Title* into a *Slug* with one call to `slugify`. The same *Title* always gives the same *Slug*. A *Slug* is at most 50 characters by default and is cut only between *Slug parts*. A *Title* with nothing usable in it raises an error instead of giving an empty *Slug*.

## Goals
- One predictable, tested way to make a *Slug* from a *Title*.
- Every *Slug* uses only lowercase ASCII letters, digits and single hyphens, and is never empty.
- Every *Slug* fits a length limit the *Library user* can rely on, and ends on a whole *Slug part* whenever it can.
- A *Title* that can't make a *Slug* fails loudly.

## Non-goals
- Making a *Slug* unique among existing ones (for example `hello-world-2`).
- Spelling out letters from other scripts in ASCII (for example `Ж` → `zh`).

## User journey
1. **Library user** passes a *Title* as a string to `slugify`, such as `"Café: Hello, World!"`, and gets back its *Slug* as a string, here `"cafe-hello-world"`. → AC1, AC2
2. **Library user** uses the *Slug* in a URL. → AC1

**Alternatives and failures**
- The *Title* has letters with no ASCII form, such as `"Tokyo 日本 2026"`: the **Library user** gets `tokyo-2026`. → AC3
- The *Title* has no letters or digits that can appear in a *Slug*, such as `""`, `"!!!"` or `"日本"`: the **Library user** gets a `ValueError` whose message shows that *Title*, and picks their own fallback, such as an id. → AC4
- The **Library user** passes something that is not a string, such as `None` or `123`: they get a `TypeError`. → AC5
- The *Title* is long: the **Library user** gets a *Slug* of at most 50 characters that ends on a whole *Slug part*. → AC6
- The first *Slug part* alone is longer than the limit: the **Library user** gets that part cut at the limit. → AC7
- The **Library user** passes `max_length=80` for a different limit, or `max_length=None` for no limit. → AC6, AC8
- The **Library user** passes a `max_length` that is not a whole number of at least 1, such as `0`, `"50"` or `True`: they get a `TypeError` or `ValueError`. → AC9

## Requirements & acceptance criteria

### AC1 — Runs of letters and digits joined by single hyphens
- **Given** a *Title* that has at least one ASCII letter or digit after AC2
- **When** the **Library user** calls `slugify(title)`
- **Then** each run of ASCII letters and digits, after AC2, becomes a *Slug part*, lowercased and in order; the *Slug parts* are joined by single hyphens and the result is cut to the maximum length as AC6 and AC7 say
- **And** every other character (spaces, punctuation, apostrophes, underscores, slashes) only separates runs, so the result never starts or ends with a hyphen and never has two hyphens in a row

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
- **Then** it raises `ValueError` with the message `title has no letters or digits that can appear in a slug: ` followed by `repr()` of the *Title* as given, in full
- **And** `slugify("!!!")` gives the message `title has no letters or digits that can appear in a slug: '!!!'`, and `slugify("")` gives `title has no letters or digits that can appear in a slug: ''`

### AC5 — Input that is not a string raises TypeError
- **Given** a value that is not a `str`, such as `None`, `123` or `b"bytes"`
- **When** the **Library user** calls `slugify(value)`
- **Then** it raises `TypeError` with a message that names the type it got, such as `title must be a str, not int`

### AC6 — A Slug longer than the maximum length keeps the whole Slug parts that fit
- **Given** a *Title* whose full *Slug* (AC1–AC3) is longer than the maximum length, which is `max_length` if the **Library user** passes it and 50 otherwise
- **And** the first *Slug part* is no longer than the maximum length
- **When** the **Library user** calls `slugify(title)` or `slugify(title, max_length=n)`
- **Then** the result is as many whole *Slug parts* from the start of the full *Slug* as fit, joined by single hyphens, so that it is no longer than the maximum length
- **And** given a *Title* whose full *Slug* is no longer than the maximum length, the result is that full *Slug*, unchanged

### AC7 — A first Slug part longer than the maximum length is cut at the limit
- **Given** a *Title* whose first *Slug part* is longer than the maximum length
- **When** the **Library user** calls `slugify(title)` or `slugify(title, max_length=n)`
- **Then** the result is that *Slug part* cut to its first `n` characters, where `n` is the maximum length (AC6)

### AC8 — max_length=None turns the limit off
- **Given** any *Title* that can make a *Slug*
- **When** the **Library user** calls `slugify(title, max_length=None)`
- **Then** the result is the full *Slug* (AC1–AC3), however long it is

### AC9 — A max_length that is not a whole number of at least 1 is rejected
- **Given** a `max_length` that is not `None` and not an `int`, or is a `bool`, such as `"50"`, `5.0` or `True`
- **When** the **Library user** calls `slugify(title, max_length=value)`
- **Then** it raises `TypeError` with a message that names the type it got, such as `max_length must be an int or None, not str`
- **And** given an `int` below 1, such as `0` or `-5`, it raises `ValueError` with a message that names the value, such as `max_length must be at least 1, not 0`
- **And** these checks happen before the *Title*'s content is checked, so `slugify("!!!", max_length=0)` raises the `max_length` error

## Decisions
- **D1 — Letters outside ASCII: use the ASCII equivalent where Unicode defines one (accents dropped, `ß` → `ss`), treat the rest as separators.** Chosen over keeping Unicode letters in the *Slug* (not URL-safe without encoding) and spelling out every script in ASCII (needs a dependency, which the constitution rules out). *(Assumed (headless))*
- **D2 — Every character that is not an ASCII letter or digit is a separator, apostrophes included** (`"Don't stop"` → `don-t-stop`). Chosen over dropping apostrophes so words stay whole, because one rule for all punctuation is simpler and predictable. *(Assumed (headless))*
- **D3 — Cap every *Slug* at 50 characters by default; `max_length` sets a different limit, and `max_length=None` turns it off.** Chosen over a fixed cap (some callers need another limit) and no cap by default (every caller would need to remember to ask for one, and URLs are hard to change once published). *(Assumed (headless))*
- **D4 — A *Title* with nothing usable raises `ValueError`.** Chosen over returning `""` or a stand-in like `untitled`, because an empty or shared *Slug* breaks URLs or makes them collide without anyone noticing. *(Assumed (headless))*
- **D5 — Arguments of the wrong type raise `TypeError`: a `title` that is not a `str`, and a `max_length` that is not an `int` or `None`, `bool` included.** Chosen over relying on type hints alone, because it matches Python built-ins and gives a clear message instead of an error from deep inside; `bool` is rejected because `max_length=True` is almost certainly a mistake. *(Assumed (headless))*
- **D6 — No de-duplication.** Chosen over adding a suffix such as `-2` for clashes, because public functions are pure (constitution) and can't see existing *Slugs*; the *Library user* handles clashes. *(Assumed (headless))*
- **D7 — `slugify(title: str, *, max_length: int | None = 50) -> str` in `textkit/__init__.py`.** Chosen over a separate module, because `word_count` lives there and one more small function doesn't need its own file; `max_length` is keyword-only so a bare number such as `slugify(t, 50)` can't be passed by mistake. *(Assumed (headless))*
- **D8 — Cut only between *Slug parts*; a first *Slug part* longer than the limit is cut at the limit.** Chosen over cutting only where the *Title* had whitespace (depends on more than the *Slug*), returning an over-long first part (breaks the limit) and raising `ValueError` (a valid *Title* would fail). *(Assumed (headless))*

## Implementation

**Components used:** none

`slugify(title: str, *, max_length: int | None = 50) -> str` lives in `textkit/__init__.py` next to `word_count`, with type hints and a docstring (constitution). It uses only the standard library (`unicodedata`, `re`):

1. If `title` is not an instance of `str`, raise `TypeError(f"title must be a str, not {type(title).__name__}")` (AC5).
   If `max_length` is not `None` and is a `bool` or not an `int`, raise `TypeError(f"max_length must be an int or None, not {type(max_length).__name__}")`; if it is an `int` below 1, raise `ValueError(f"max_length must be at least 1, not {max_length}")` (AC9). Both checks run before step 4.
2. `casefold()` the title (so `ß` becomes `ss`), normalise it with `unicodedata.normalize("NFKD", ...)`, then drop characters where `unicodedata.combining(ch)` is non-zero (AC2).
3. Find runs with `re.findall(r"[a-z0-9]+", ...)`; every other character, including letters with no ASCII form, separates runs (AC1, AC3).
4. If there are no runs, raise `ValueError(f"title has no letters or digits that can appear in a slug: {title!r}")`, using the original `title`, not the folded one (AC4); otherwise `slug = "-".join(runs)` (AC1).
5. If `max_length` is `None` or `len(slug) <= max_length`, return `slug` (AC6, AC8). If `len(runs[0]) > max_length`, return `runs[0][:max_length]` (AC7). Otherwise add whole runs from the start while the joined length stays within `max_length`, and return them joined by hyphens (AC6).

`README.md` describes `slugify`, including `max_length` and its default (constitution: definition of done).

Risk: long *Titles* give shortened *Slugs* unless the *Library user* passes `max_length=None`. Two *Titles* that differ only after the limit give the same *Slug* (D6).

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` `SlugRunsTest` | `textkit/__init__.py` `slugify` |
| AC2 | `tests/test_slugify.py` `AccentFoldingTest` | `textkit/__init__.py` `slugify` |
| AC3 | `tests/test_slugify.py` `NonAsciiSeparatorTest` | `textkit/__init__.py` `slugify` |
| AC4 | `tests/test_slugify.py` `EmptySlugTest` | `textkit/__init__.py` `slugify` |
| AC5 | `tests/test_slugify.py` `NonStringTest` | `textkit/__init__.py` `slugify` |
| AC6 | `tests/test_slugify.py` `LengthCapTest` | `textkit/__init__.py` `slugify` |
| AC7 | `tests/test_slugify.py` `LongFirstPartTest` | `textkit/__init__.py` `slugify` |
| AC8 | `tests/test_slugify.py` `NoLimitTest` | `textkit/__init__.py` `slugify` |
| AC9 | `tests/test_slugify.py` `BadMaxLengthTest` | `textkit/__init__.py` `slugify` |
