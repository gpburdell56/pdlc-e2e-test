# Component: Run splitting

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git.

## Purpose
Run splitting reads the Runs of a Title and cuts a list of Runs back to whole Runs that fit within a length limit. Slugs and File names both follow these rules, so a Title's accents and symbols are read the same way in both.

## Interface
- `split_runs(text: str, lower: bool = False) -> list[str]`: the Runs of `text`, in order. An empty list if `text` has no letters or digits.
- `fit_runs(runs: list[str], joiner: str, limit: int) -> str`: the leading Runs joined by `joiner`, at most `limit` characters long. A capability passes at least one Run and a `limit` of at least 1.
- Both live in the private module `textkit/_runs.py`. They are not exported from `textkit`; capabilities import them.
- Neither raises an error. A capability that rejects a Title with no letters or digits does so itself.

## Guarantees

### G1 — Reading Runs
- **Given** a Title, and whether to lowercase it
- **When** a capability calls `split_runs` with them
- **Then** it returns the Title's Runs in order, read after Unicode NFC normalization and then, if asked, after `str.lower()`. A letter or digit is a character for which `str.isalnum()` is true, from any script. Every other character, including whitespace, punctuation, underscores and combining marks left over, only separates Runs. A Title with no letters or digits gives an empty list. An accented letter gives the same Runs whether it is written as one character or as a letter followed by a combining accent

### G2 — Fitting Runs within a limit
- **Given** one or more Runs, a joiner and a limit of at least 1
- **When** a capability calls `fit_runs` with them
- **Then** it returns the longest sequence of those Runs, from the first, joined by the joiner, that is at most `limit` characters long, with no joiner at the end. If the first Run alone is longer than `limit`, it returns that Run's first `limit` characters. Length is counted with `len`, in characters

## Decisions
- **D1 — Normalize the Title to Unicode NFC before reading it.** Chosen over reading it as given, because a combining accent is not a letter, so `"Cafe\u0301"` would read as `cafe` while `"Café"` reads as `café`: two results for one visible Title.
- **D2 — A letter or digit is a character for which `str.isalnum()` is true.** Chosen over a regular expression such as `[a-z0-9]` or matching Unicode categories by hand, because it keeps letters from every script with the standard library alone.
- **D3 — Every character that isn't a letter or digit is a separator, apostrophes included** (`"Don't Panic"` gives the Runs `Don` and `t`). Chosen over deleting apostrophes without a separator, because one rule for all punctuation is simpler to predict.
- **D4 — Lowercasing, when asked, happens after NFC and before splitting.** Chosen over lowercasing each Run after splitting, because a few letters gain a combining mark when lowercased (`"İ".lower()`), and that mark must act as a separator, as for any other non-letter.
- **D5 — Shorten by dropping whole Runs from the end; cut the first Run hard only when it alone is over the limit.** Chosen over a plain cut at the limit, which splits a Run or leaves a trailing joiner, and, for an over-long first Run, over keeping it whole or raising an error, because "at most the limit" must always hold and shortening must never give an empty result.

## Implementation
- `textkit/_runs.py` holds `split_runs` and `fit_runs`, with type hints and docstrings. Standard library only (`unicodedata`); no state, no I/O.
- `split_runs`: `unicodedata.normalize("NFC", text)`, then `.lower()` if `lower` is true, then replace each character for which `isalnum()` is false with a space and `.split()`.
- `fit_runs`: start from `runs[0][:limit]`, then add each next Run with the joiner in front while the result stays within `limit`; stop at the first Run that doesn't fit.
- No checks for an empty `runs` list or a `limit` below 1: every caller passes valid values, and the coding rules say not to re-check them.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_runs.py` | `textkit/_runs.py` `split_runs` |
| G2 | `tests/test_runs.py` | `textkit/_runs.py` `fit_runs` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
