# Component: Title folding

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git.

## Purpose
**Title folding** turns a **Title** into its **Title words** and joins them into a name that fits a length limit. Both `slugify` and `safe_file_name` follow it, so a **Title** gives the same words in a **Slug** and in a **File name**.

## Interface
- `title_words(title: str) -> list[str]`: the **Title words** of the **Title**, in order, case kept. Raises `ValueError` when there are none (G2).
- `join_within(words: list[str], joiner: str, limit: int) -> str`: the words joined by `joiner`, cut to at most `limit` characters (G3). `words` is never empty, `joiner` is one character and `limit` is at least 1; internal callers guarantee this.
- Both live in the private module `textkit/_title_folding.py`. They are not exported from `textkit`.

## Guarantees

### G1 — Title words
- **Given** a **Title** with at least one ASCII letter or digit once accents are removed
- **When** `title_words` is called with it
- **Then** it returns the runs of ASCII letters and digits, in order and with their case kept; each accented letter counts as its letter without the accent (`"Café Menü!"` gives `["Cafe", "Menu"]`), and every other character, including non-ASCII characters with no accent to remove such as `日`, `ß`, `ﬁ` or `²`, and apostrophes, counts as a separator

### G2 — Nothing to keep is an error
- **Given** a **Title** with no ASCII letters or digits once accents are removed
- **When** `title_words` is called with it
- **Then** it raises `ValueError` with the message `title has no ASCII letters or digits: ` followed by the whole **Title** as given, as Python's `repr` writes it

### G3 — Join within a limit
- **Given** a list of **Title words**, a joiner and a limit
- **When** `join_within` is called with them
- **Then** the result is the longest run of leading words, joined by the joiner, that fits in the limit; if the first word alone is longer than the limit, the result is its first `limit` characters

## Decisions
- **D1 — Fold accents, treat other non-ASCII characters as separators.** Chosen over keeping all Unicode letters and digits, and over dropping all non-ASCII without folding, because **Slugs** and file names are conventionally ASCII and folding keeps common Latin **Titles** readable. Only accents fold (Unicode NFD): compatibility forms such as `ﬁ`, `²` or fullwidth `Ａ` are separators, chosen over folding them too (Unicode NFKD) because the narrower rule is easier to predict.
- **D2 — Every character that isn't an ASCII letter or digit is a separator, apostrophes included.** Chosen over dropping apostrophes (`"dont-stop"`) because one rule for all such characters is easier to predict.
- **D3 — Raise `ValueError` when nothing is left.** Chosen over returning an empty list, an empty name or a placeholder such as `"untitled"`, because an empty name breaks a URL or a file silently, and the **Caller** knows best what fallback fits.
- **D4 — Cut after the last whole word; a first word longer than the limit is cut at the limit.** Chosen over a hard cut at the limit, because a name that ends mid-word (`"how-to-configure-the-netw"`) reads badly, and over returning the whole long word or raising `ValueError`, because **Callers** rely on the limit and such a **Title** can still give a usable name.
- **D5 — Keep case; each capability chooses its own case and joiner.** Chosen over lowercasing here, because a **File name** keeps case and a **Slug** doesn't.
- **D6 — A private module, not public functions.** Chosen over exporting `title_words` and `join_within`, because **Callers** need only `slugify` and `safe_file_name`, and a private module keeps the public surface small.

## Implementation
- `title_words`: `unicodedata.normalize("NFD", title)`, drop characters where `unicodedata.combining(ch)` is non-zero, then `re.findall(r"[A-Za-z0-9]+", ...)`. If the list is empty, raise `ValueError(f"title has no ASCII letters or digits: {title!r}")`, quoting the original `title`.
- `join_within`: join the words; if the result is longer than `limit`, take its first `limit + 1` characters and cut at the last `joiner` in them; if there is none, take the first `limit` characters. Looking at `limit + 1` characters keeps a word that ends exactly at the limit.
- Standard library only (`unicodedata`, `re`); no I/O and no global state.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_title_folding.py` | `textkit/_title_folding.py` `title_words` |
| G2 | `tests/test_title_folding.py` | `textkit/_title_folding.py` `title_words` |
| G3 | `tests/test_title_folding.py` | `textkit/_title_folding.py` `join_within` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
