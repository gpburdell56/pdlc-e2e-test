# Component: Title splitting

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:title-splitting`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Purpose
Title splitting turns a Title into its Title parts, joins Title parts within a length limit, and checks the limit a Caller passes. Slugs and File names both use it, so a Title's accents, symbols and long names are handled the same way in both.

## Interface
All three functions are in the private module `textkit/_parts.py`. They are not exported from `textkit`, and Callers don't use them.

- `title_parts(title: str) -> list[str]`: the Title parts of `title`, in order. The list is empty when the Title has none.
- `join_parts(parts: list[str], separator: str, limit: int | None) -> str`: joins a non-empty list of Title parts with `separator`, within `limit`.
- `check_limit(max_length: object) -> None`: raises if `max_length` isn't a valid limit. It returns nothing.

The capability that calls these functions checks the Title's type first, and raises its own error when the list of Title parts is empty.

## Guarantees

### G1 — A Title splits into Title parts
- **Given** a Title
- **When** a capability calls `title_parts(title)`
- **Then** each character that has a plain ASCII form (`é` → `e`, `ﬁ` → `fi`, `²` → `2`) is replaced by that form. Every other character that isn't an ASCII letter or digit, apostrophes and non-ASCII characters with no plain ASCII form included, separates Title parts (`"a日b"` → `["a", "b"]`, `"Don't"` → `["Don", "t"]`). Letter case is kept (`"Crème Brûlée!"` → `["Creme", "Brulee"]`), and the result holds no empty strings.

### G2 — Title parts are joined within a limit, cut on a part boundary
- **Given** a non-empty list of Title parts, a separator, and a limit that is `None` or an `int` of 1 or more
- **When** a capability calls `join_parts(parts, separator, limit)`
- **Then** with limit `None`, or when all the parts joined by the separator fit within the limit, it returns them all joined. Otherwise it returns as many leading parts, joined by the separator, as fit within the limit. If the first part alone is longer than the limit, it returns the first `limit` characters of that part.

### G3 — A bad limit is rejected
- **Given** a `max_length` that isn't an `int` or `None` (a `bool` counts as not an `int`), or an `int` below 1
- **When** a capability calls `check_limit(max_length)`
- **Then** it raises TypeError with the message `max_length must be an int or None, not <type name>`, or ValueError with the message `max_length must be at least 1`. For `None` or an `int` of 1 or more it returns without raising.

## Decisions
- **D1 — Replace each character with its plain ASCII form, and treat characters with no such form as separators.** A plain ASCII form is what Unicode compatibility decomposition gives once accent marks are removed (`é` → `e`, `²` → `2`). Chosen over keeping Unicode letters, dropping every non-ASCII character, or dropping characters with no ASCII form, because it gives readable, safe names for most Latin-script Titles and never joins two words into one (`"a日b"` gives two Title parts, not `"ab"`).
- **D2 — Every character that isn't an ASCII letter or digit separates Title parts, apostrophes included.** Chosen over removing apostrophes because one rule is simpler to predict and test.
- **D3 — Cut on a Title part boundary, and cut a first Title part that is longer than the limit at the limit.** Chosen over cutting on a Word of the Title (`"Don't"` is one Word but two Title parts), returning a too-long first part whole, or raising ValueError, because staying within the limit protects URLs, file systems and storage, so it matters more than keeping a part whole.
- **D4 — Raise TypeError for a limit that isn't an `int` or `None`, `bool` included, and ValueError for one below 1.** Chosen over clamping bad values to 1 or treating 0 as no limit, because a silent fallback hides the Caller's mistake, and `None` already means no limit.
- **D5 — Title parts keep their letter case, and each capability chooses its own letter case and separator.** Chosen over lowercasing inside the component, because File names keep the Title's letter case and Slugs don't.
- **D6 — The functions live in the private module `textkit/_parts.py` and are not exported.** Chosen over public functions, because they are steps inside `slugify` and `safe_filename`, not something a Caller needs.

## Implementation
Standard library only.

- `title_parts`: `unicodedata.normalize("NFKD", title)`, then remove the characters for which `unicodedata.combining(c)` is non-zero, then `re.split(r"[^A-Za-z0-9]+", ...)` and keep the non-empty parts.
- Don't use `.encode("ascii", "ignore")`: it removes characters with no ASCII form before the split sees them, which joins words (`"a日b"` → `"ab"`) and breaks D1.
- `join_parts`: if `limit` is `None` or the joined string fits, return it. Otherwise start from `parts[0][:limit]` and add each next part, with the separator, while the length stays within `limit`; stop at the first part that doesn't fit. Every Title part is ASCII, so the length counts the result's characters.
- `check_limit`: `type(max_length) is not int` rather than `isinstance`, so `True` and `False` are rejected.
- Capabilities that lowercase do it after `title_parts`. This gives the same parts as lowercasing first, because after the decomposition no character outside ASCII lowercases to an ASCII letter.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_parts.py` | `textkit/_parts.py` `title_parts` |
| G2 | `tests/test_parts.py` | `textkit/_parts.py` `join_parts` |
| G3 | `tests/test_parts.py` | `textkit/_parts.py` `check_limit` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
