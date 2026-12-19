# Component: ASCII parts

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:ascii-parts`).

<!-- Assumed (headless): nobody could answer the build interview; every answer below is the recommended one. Review in the pull request. -->

## Purpose
ASCII parts holds the rules that turn a Text, such as a Title, into runs of ASCII letters and digits, and that cut those runs to fit a length limit. Slugs and File names both follow these rules, so a Title is cleaned and shortened the same way wherever textkit uses it.

## Interface
A private module, `textkit/_ascii_parts.py`. Callers outside textkit don't use it.

- `ascii_parts(text: str) -> list[str]`: the runs of ASCII letters and digits in `text`, in order, case kept. Returns `[]` when there are none.
- `fit_parts(parts: list[str], separator: str, max_length: int | None) -> str`: `parts` joined by `separator`, cut to fit `max_length`. `parts` is never empty and `max_length` is never below 1: the public function checks both first.
- `check_max_length(max_length: object, minimum: int) -> None`: raises TypeError or ValueError for a bad `max_length`; returns `None` for a good one.

## Guarantees

### G1 — Text becomes runs of ASCII letters and digits
- **Given** a `str`
- **When** textkit calls `ascii_parts(text)`
- **Then** each character is replaced by its Plain ASCII form, and the result is every maximal run of ASCII letters and digits, in order, with case kept. Every other character separates runs, apostrophes and characters with no Plain ASCII form included: `"Crème Brûlée"` gives `["Creme", "Brulee"]`, `"Don't"` gives `["Don", "t"]` and `"a日b"` gives `["a", "b"]`.

### G2 — Parts are cut between parts to fit a limit
- **Given** a non-empty list of parts, a separator, and a `max_length` that is `None` or an `int` of 1 or more
- **When** textkit calls `fit_parts(parts, separator, max_length)`
- **Then** it returns the parts joined by the separator when that fits within `max_length`, or when `max_length` is `None`. Otherwise it returns as many leading parts, joined by the separator, as fit. If the first part alone is longer than `max_length`, it returns the first `max_length` characters of that part.

### G3 — A bad limit is rejected
- **Given** a `max_length` and a minimum
- **When** textkit calls `check_max_length(max_length, minimum)`
- **Then** it raises TypeError with a message that names the type it got if `max_length` isn't an `int` or `None` (a `bool` counts as not an `int`). It raises ValueError with a message that says `max_length` must be at least that minimum if it is an `int` below the minimum. Otherwise it returns `None`.

## Decisions
- **D1 — Replace each character with its Plain ASCII form, and treat characters with no such form as separators.** Chosen over keeping Unicode letters, dropping every non-ASCII character, or dropping characters with no Plain ASCII form, because it gives readable, ASCII-only results for most Latin-script Titles and never joins two words into one (`"a日b"` gives `a` and `b`, not `ab`).
- **D2 — Every character that isn't an ASCII letter or digit separates runs, apostrophes included.** Chosen over removing apostrophes because one rule is simpler to predict and test.
- **D3 — Cut between parts, and cut a first part that is longer than the limit at the limit.** Chosen over cutting on a Word of the Title (`"Don't"` is one Word but two parts), returning a too-long first part whole, or raising ValueError, because a result within the limit matters more than keeping a part whole.
- **D4 — A private module inside textkit, not a public function.** Chosen over exporting the helpers from `textkit` because Callers need Slugs and File names, not the parts; a private module keeps the public interface small.

## Implementation

- `textkit/_ascii_parts.py`, standard library only, with type hints and docstrings.
- `ascii_parts`: `unicodedata.normalize("NFKD", text)` gives each character's compatibility decomposition (`é` → `e` plus an accent mark, `ﬁ` → `fi`, `²` → `2`). Remove the accent marks: the characters for which `unicodedata.combining(c)` is non-zero. Then `re.split(r"[^A-Za-z0-9]+", ...)` and keep the non-empty pieces. Any non-ASCII character left after the decomposition matches `[^A-Za-z0-9]`, so it separates runs (D1).
- Don't use `.encode("ascii", "ignore")`: it removes characters with no ASCII form before the split sees them, which joins words (`"a日b"` → `"ab"`) and breaks D1.
- `fit_parts`: join the parts; if `max_length` is not `None` and the result is longer, start from the first part and keep each next one while the joined length stays within `max_length`. If not even the first part fits, return its first `max_length` characters.
- `check_max_length`: use `type(max_length) is not int` rather than `isinstance`, so `True` and `False` are rejected.
- Tests call the private functions directly from `tests/test_ascii_parts.py`. The tests of each capability under **Used by** keep proving the same behaviour through its public function.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_ascii_parts.py` | `textkit/_ascii_parts.py` `ascii_parts` |
| G2 | `tests/test_ascii_parts.py` | `textkit/_ascii_parts.py` `fit_parts` |
| G3 | `tests/test_ascii_parts.py` | `textkit/_ascii_parts.py` `check_max_length` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
