# Component: Title groups

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:title-groups`).

## Purpose
Title groups splits a Title into its Groups, with letter case kept, and shortens Groups joined by a separator to a maximum length, at whole Groups. Slugs and File names use it so that the same Title gives the same Groups, shortened the same way, in both.

## Interface
- `_title_groups(title: str) -> list[str]`: the Title's Groups, in order. Returns an empty list when the Title has none; each capability decides what to do then.
- `_fit_groups(groups: list[str], separator: str, limit: int) -> str`: the Groups joined by `separator` (one character), shortened to at most `limit` characters. Callers pass a non-empty list and a `limit` of 1 or more; checking their own arguments is each capability's job.

Both are private functions in `textkit/__init__.py`.

## Guarantees

### G1 — Groups are the runs of ASCII letters and digits, case kept
- **Given** a Title, after accented letters are folded (G2) and apostrophes are dropped (G3)
- **When** a capability calls `_title_groups(title)`
- **Then** it returns each maximal run of ASCII letters and digits in that Title as a Group, in order, with each letter in the case it had
- **And** every other ASCII character only separates Groups and appears in none of them

### G2 — Accented letters become plain ASCII letters
- **Given** a Title with letters that Unicode splits into an ASCII letter plus accent marks, such as `é` or `Å`
- **When** a capability calls `_title_groups(title)`
- **Then** each such letter appears in its Group as that ASCII letter, in the same case, so `"Ångström"` gives `["Angstrom"]`
- **And** other non-ASCII characters, including letters that Unicode doesn't split this way such as `ø`, `ß` or `日`, are left out as if they were not there, so `"Straße"` gives `["Strae"]`

### G3 — Apostrophes are dropped
- **Given** a Title with a straight (`'`) or curly (`’`) apostrophe
- **When** a capability calls `_title_groups(title)`
- **Then** the apostrophe is removed without splitting a Group, so `"Don't Panic"` gives `["Dont", "Panic"]`

### G4 — Shortening keeps the leading whole Groups that fit
- **Given** Groups whose first Group has `limit` characters or fewer
- **When** a capability calls `_fit_groups(groups, separator, limit)`
- **Then** if the Groups joined by `separator` have `limit` characters or fewer, it returns that joined text unchanged
- **And** otherwise it returns the most leading whole Groups that fit in `limit` characters, joined by `separator`, with no separator at the end

### G5 — A first Group longer than the limit is cut
- **Given** Groups whose first Group is longer than `limit`
- **When** a capability calls `_fit_groups(groups, separator, limit)`
- **Then** it returns the first `limit` characters of that Group

## Decisions
- **D1 — Fold accented letters to ASCII and leave out what has no ASCII form.** Chosen over keeping Unicode letters, or dropping all non-ASCII characters without folding, because ASCII names work everywhere and `"Café"` should give `"Cafe"`, not `"Caf"`. *(Assumed (headless))*
- **D2 — Drop apostrophes instead of treating them as separators.** Chosen over splitting `"Don't"` into `"Don"` and `"t"`, because `"Dont"` reads better. *(Assumed (headless))*
- **D3 — Shorten at whole Groups, cutting a Group only when the first Group alone is too long.** Chosen over a plain cut at `limit` characters, because that leaves half Groups such as `"introduc"` or a trailing separator; over cutting at the Title's Words, because Words don't line up with Groups (`"rock&roll"` is one Word but two Groups); and over raising an error or going over the limit when the first Group is too long, because the Caller asked for at most `limit` characters and a name is never empty. *(Assumed (headless))*
- **D4 — Keep letter case in the Groups and leave lower-casing to the capability.** Chosen over returning lower-case Groups, because File names keep case while Slugs don't, and lower-casing a Group never changes where Groups split. *(Assumed (headless))*

## Implementation
- **Groups:** remove `'` and `’`; apply Unicode NFKD to the Title and encode it to ASCII, ignoring what doesn't fit (this splits `é` into `e` plus an accent mark and drops the mark); return `re.findall(r"[A-Za-z0-9]+", ...)` on the result. Standard library only (`unicodedata`, `re`).
- **Shortening:** join the Groups with `separator`. If the result is longer than `limit`, take its first `limit + 1` characters. If that has a separator, keep everything before the last one; if not, keep the first `limit` characters (G5). Looking one character past the limit means a Group that ends exactly at the limit is kept whole.
- **Risks:** letters such as `ß`, `ø` and `ł` have no NFKD decomposition, so they are left out (`"Ørsted"` gives `["rsted"]`). This follows D1 and G2.
- **Tests:** the guarantees are tested through the public functions that use them, so the private functions can change freely. Each guarantee has tests in both capabilities' test files; in `tests/test_slugify.py`, the AC1 tests also prove G1.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_slugify.py`, `tests/test_safe_filename.py` | `textkit/__init__.py` `_title_groups` |
| G2 | `tests/test_slugify.py`, `tests/test_safe_filename.py` | `textkit/__init__.py` `_title_groups` |
| G3 | `tests/test_slugify.py`, `tests/test_safe_filename.py` | `textkit/__init__.py` `_title_groups` |
| G4 | `tests/test_slugify.py`, `tests/test_safe_filename.py` | `textkit/__init__.py` `_fit_groups` |
| G5 | `tests/test_slugify.py`, `tests/test_safe_filename.py` | `textkit/__init__.py` `_fit_groups` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
