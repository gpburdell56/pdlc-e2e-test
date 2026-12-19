# Component: Name cleaner

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:name-cleaner`).

## Purpose
The *Name cleaner* holds the rules that `slugify` and `safe_filename` must share. It splits a *Text* into runs of ASCII letters and digits, keeping their case. It joins as many whole runs as fit in a length. It also checks a `max_length` argument. Sharing it means a *Slug* and a *File name* made from the same *Title* clean accents, symbols and length the same way.

## Interface
Private helpers in `textkit/_name_cleaner.py`. They are not part of the public API.

- `name_runs(text: str) -> list[str]`: the runs of ASCII letters and digits in `text`, in order (G1, G2).
- `fit_runs(runs: list[str], separator: str, max_length: int | None) -> str`: as many whole runs from the start as fit, joined by `separator` (G3).
- `check_max_length(max_length: object) -> None`: raises if `max_length` is not `None` or a whole number of at least 1 (G4).

## Guarantees

### G1 — Letters and digits with an ASCII equivalent become ASCII, in the same case
- **Given** a *Text* with letters or digits that have an ASCII equivalent: accented letters such as `é` or `Ü`, and other forms such as `ß`, `ẞ`, `ﬁ` or full-width `２`
- **When** a caller calls `name_runs(text)`
- **Then** each such character becomes its ASCII equivalent and keeps its case: an uppercase character becomes uppercase ASCII and any other character becomes lowercase ASCII. So `"Café Über"` gives `["Cafe", "Uber"]`, `"Straße"` gives `["Strasse"]`, `"STRAẞE"` gives `["STRASSE"]` and `"２０２６"` gives `["2026"]`
- **And** ASCII letters keep their case, so `"HeLLo"` gives `["HeLLo"]`

### G2 — Every other character separates runs
- **Given** a *Text* with characters that are not ASCII letters or digits after G1: spaces, punctuation, apostrophes, underscores, hyphens, slashes, and letters with no ASCII form such as `日本` or `Ж`. This includes letters such as `ℍ`, which become an ASCII letter only through NFKD and not through casefolding, so they are not lowercase ASCII after G1
- **When** a caller calls `name_runs(text)`
- **Then** those characters only separate runs and never appear in them. So `"a日本b"` gives `["a", "b"]`, `"Don't_stop"` gives `["Don", "t", "stop"]`, and a *Text* with no ASCII letters or digits after G1, such as `""`, `"!!!"` or `"日本"`, gives `[]`

### G3 — Only whole runs that fit are kept
- **Given** a non-empty list of runs, a separator and a `max_length`
- **When** a caller calls `fit_runs(runs, separator, max_length)`
- **Then** if `max_length` is `None`, or all the runs joined by the separator are no longer than `max_length`, the result is all the runs joined by the separator
- **And** otherwise, if the first run is no longer than `max_length`, the result is as many whole runs from the start as fit within `max_length`, joined by the separator
- **And** otherwise the result is the first run cut to its first `max_length` characters

### G4 — A max_length that is not a whole number of at least 1 is rejected
- **Given** a `max_length` that is not `None` and not an `int`, or is a `bool`, such as `"50"`, `5.0` or `True`
- **When** a caller calls `check_max_length(value)`
- **Then** it raises `TypeError` with the message `max_length must be an int or None, not ` followed by the name of the type, such as `max_length must be an int or None, not str`
- **And** given an `int` below 1, such as `0` or `-5`, it raises `ValueError` with the message `max_length must be at least 1, not ` followed by the value, such as `max_length must be at least 1, not 0`
- **And** given `None` or an `int` of at least 1, it returns without raising

## Decisions
- **D1 — Fold each character on its own: casefold it, decompose it with NFKD, drop combining marks, keep only lowercase ASCII letters and digits, then uppercase the result if the character was uppercase.** Chosen over folding the whole *Text* at once (loses case, which a *File name* keeps) and folding only with NFKD (misses `ß` → `ss`). Lowercased, these runs are the *Slug parts* that 001 AC1–AC3 describe. *(Assumed (headless))*
- **D2 — Private helpers in their own module, `textkit/_name_cleaner.py`.** Chosen over adding them to `textkit/__init__.py` (mixes private helpers with the public API) and making them public (more API to support for no caller who asked). *(Assumed (headless))*

## Implementation
`textkit/_name_cleaner.py` uses only the standard library (`unicodedata`, `re`). All three functions are pure and have type hints and docstrings (constitution).

- `name_runs`: for each character `ch`, take `unicodedata.normalize("NFKD", ch.casefold())`, drop characters where `unicodedata.combining(c)` is non-zero, replace every character that is not in `[a-z0-9]` with a space, and call `.upper()` on the result if `ch.isupper()`. Join the results and return `re.findall(r"[A-Za-z0-9]+", ...)` (G1, G2). Keeping only `[a-z0-9]` after the casefold matters: a character such as `ℍ` folds to uppercase `H` and is a separator, as in `slugify`.
- `fit_runs`: the same cutting rule as `slugify` uses, with the separator as a parameter (G3).
- `check_max_length`: the same checks and messages as `slugify` uses (G4).

Risk: `slugify` must give exactly the same results after it moves onto these helpers. The existing `tests/test_slugify.py` proves that.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_name_cleaner.py` `AsciiFoldingTest` | `textkit/_name_cleaner.py` `name_runs` |
| G2 | `tests/test_name_cleaner.py` `SeparatorTest` | `textkit/_name_cleaner.py` `name_runs` |
| G3 | `tests/test_name_cleaner.py` `FitRunsTest` | `textkit/_name_cleaner.py` `fit_runs` |
| G4 | `tests/test_name_cleaner.py` `CheckMaxLengthTest` | `textkit/_name_cleaner.py` `check_max_length` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-filenames/spec.md`
