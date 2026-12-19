# Component: Name builder

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:name-builder`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Purpose
The Name builder turns a Text into its ASCII parts and joins them back together within a length limit. Slugs and File names both follow these rules, so the same Title gives the same parts in both, and both are shortened the same way.

## Interface
Module `textkit/_names.py`. It is internal: its functions are not exported from `textkit`, and only textkit's own modules call them.

- `ascii_parts(text: str) -> list[str]`: the ASCII parts of `text`, in order, with their case kept. An empty list when there are none.
- `join_within(parts: list[str], separator: str, limit: int | None) -> str`: joins a non-empty list of parts with `separator`, cut to fit `limit`.
- `check_max_length(max_length: object) -> None`: raises if `max_length` is not a valid limit; returns nothing otherwise.

## Guarantees

### G1 — A Text splits into its ASCII parts
- **Given** a Text
- **When** a capability calls `ascii_parts(text)`
- **Then** each character is first replaced by its Plain ASCII form, if it has one. The result is the runs of ASCII letters and digits that are left, in order and with their case kept. Every other character, including a non-ASCII character with no Plain ASCII form, ends a run (`"Don't"` gives `["Don", "t"]`, `"a日b"` gives `["a", "b"]`). A Text with no ASCII letter or digit gives `[]`.

### G2 — Parts are joined within a limit, cut on a part boundary
- **Given** a non-empty list of parts, a separator, and a limit that is `None` or an `int` of 1 or more
- **When** a capability calls `join_within(parts, separator, limit)`
- **Then** if the limit is `None`, or the parts joined by the separator are no longer than the limit, it returns them joined whole. Otherwise it returns as many leading parts, joined by the separator, as fit within the limit. If the first part alone is longer than the limit, it returns the first `limit` characters of that part.

### G3 — A bad limit is rejected
- **Given** a `max_length` that isn't an `int` or `None` (a `bool` counts as not an `int`), or an `int` below 1
- **When** a capability calls `check_max_length(max_length)`
- **Then** it raises TypeError with a message that names the type it got, or ValueError with a message that says `max_length` must be at least 1.

## Decisions
- **D1 — Replace each character with its Plain ASCII form, and treat characters with no such form as separators.** Chosen over keeping Unicode letters, dropping every non-ASCII character, or dropping characters with no ASCII form, because it gives readable, ASCII-only names for most Latin-script Text and never joins two words into one (`"a日b"` gives two parts, not `"ab"`).
- **D2 — Every character that isn't an ASCII letter or digit separates parts, apostrophes included.** Chosen over removing apostrophes because one rule is simpler to predict and test.
- **D3 — Cut on a part boundary, and cut a first part that is longer than the limit at the limit.** Chosen over cutting on a Word of the Text (`"Don't"` is one Word but two ASCII parts), returning a too-long first part whole, or raising ValueError. Keeping the result within the limit protects URLs, file systems and storage, so it matters more than keeping a part whole.
- **D4 — Raise TypeError for a `max_length` that isn't an `int` or `None`, `bool` included, and ValueError for one below 1.** Chosen over clamping bad values to 1 or treating 0 as no limit, because a silent fallback hides the Caller's mistake, and `None` already means no limit.
- **D5 — One internal module, `textkit/_names.py`, that is not exported.** Chosen over adding the functions to `textkit/slug.py` or exporting them, because both capabilities import it on equal terms, and the leading underscore keeps it out of textkit's public functions.

## Implementation
Standard library only.

- `ascii_parts`: `unicodedata.normalize("NFKD", text)` gives each character's compatibility decomposition. Remove the accent marks: the characters for which `unicodedata.combining(c)` is non-zero. Then `re.split(r"[^A-Za-z0-9]+", ...)` and keep the non-empty parts. Any non-ASCII character left matches `[^A-Za-z0-9]`, so it separates parts (D1).
- Don't use `.encode("ascii", "ignore")`: it removes characters with no ASCII form before the split sees them, which joins words (`"a日b"` → `"ab"`) and breaks D1.
- `join_within`: start from the first part and add each next one while the joined length stays within `limit`. If not even the first part fits, return `parts[0][:limit]`. Every part is ASCII, so the length counts characters of the result.
- `check_max_length`: if `max_length` is not `None` and `type(max_length) is not int`, raise `TypeError` naming its type; if it is below 1, raise `ValueError`. `type(...) is int` rather than `isinstance` rejects `True` and `False`.
- The capabilities' own tests also prove these guarantees through their public functions; `tests/test_names.py` proves them directly.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_names.py` | `textkit/_names.py` `ascii_parts` |
| G2 | `tests/test_names.py` | `textkit/_names.py` `join_within` |
| G3 | `tests/test_names.py` | `textkit/_names.py` `check_max_length` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
