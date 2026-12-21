# Component: Title groups

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git.

## Purpose
**Title groups** splits a **Text** into its groups of letters and digits and joins them with a separator, cut to at most 50 characters. A **Slug** and a **File name** both follow this rule, so it is written once.

## Interface
- `_title_groups(text: str) -> list[str]`: the groups of letters and digits in `text`, in their order. The list is empty when `text` has no letters or digits.
- `_join_within(groups: list[str], separator: str) -> str`: `groups`, which is not empty, joined by `separator`, a single character, and cut to at most 50 characters.

Both are private to `textkit`. A **Caller** never calls them; the capabilities that use them do. Letter case is the capability's choice: it changes case before calling `_title_groups`, or keeps it.

## Guarantees

### G1 — Groups of letters and digits
- **Given** a **Text**
- **When** a capability calls `_title_groups` with it
- **Then** it returns the **Text**'s groups of letters and digits, in their order, normalised to NFC
- **And** a combining mark that follows a letter, digit or mark in a group stays in that group
- **And** a combining mark that follows no letter or digit, and every other character, belongs to no group and ends any open group
- **And** it returns an empty list when the **Text** has no letters or digits

### G2 — Groups that fit are kept whole
- **Given** groups whose first group is at most 50 characters long
- **When** a capability calls `_join_within` with them and a separator
- **Then** it returns the most groups from the start that fit in 50 characters when joined by the separator, with no separator at the start or end

### G3 — A first group longer than 50 characters is cut inside it
- **Given** groups whose first group is longer than 50 characters
- **When** a capability calls `_join_within` with them and a separator
- **Then** it returns the longest start of the first group that is at most 50 characters and does not part a letter or digit from the combining marks that follow it
- **And** if the first letter or digit and its marks are together longer than 50 characters, it returns the first 50 characters of the group

## Decisions
- **D1 — Letter case stays with each capability.** Chosen over a lower-case option in the component, because a **Slug** is in lower case and a **File name** keeps the **Title**'s case. One rule for groups and the cut serves both.
- **D2 — The separator is a parameter; the limit is fixed at 50 characters, counted as Python counts a string.** Chosen over a limit the capability passes, because both capabilities use 50 characters and no criterion asks for another, and over counting UTF-8 bytes or what a reader sees as one letter, because the length of the string is what a **Caller** can check with `len`. A combining mark counts as one character.
- **D3 — Combining marks stay with the letter or digit before them.** Chosen over counting only the characters for which `str.isalnum()` is true, because that splits a **Title** in scripts such as Devanagari at every vowel sign and drops the signs. A mark that follows no letter or digit is treated like punctuation.
- **D4 — Normalise the Text to NFC.** Chosen over NFKC, which changes what the **Title** says (`²` becomes `2`, `ﬁ` becomes `fi`), and over no normalisation, which gives two results for **Title**s that look the same.
- **D5 — Cut between groups when the first group fits.** Chosen over cutting at the 50th character, which leaves part of a group, and over cutting between **Word**s, because a **Word** such as `don't` is two groups and a cut between them is just as clean.
- **D6 — Cut inside a first group longer than 50 characters.** Chosen over returning the whole group, which breaks the limit, and over failing, which rejects a **Title** that has letters. The cut keeps each letter with its marks (D3) unless even the first letter does not fit with its marks, so the result is never empty.

## Implementation
Both functions live in `textkit/__init__.py` and use only `unicodedata`.

- `_title_groups` normalises `text` to NFC, then walks its characters. A character for which `str.isalnum()` is true starts or extends a group. A combining mark (`unicodedata.category(c)` starts with `M`) extends the open group, and is treated like any other character when no group is open. Every other character closes the open group.
- The limit is the module constant `_MAX_LENGTH = 50`.
- `_join_within` adds groups from the start while the joined groups stay within the limit (G2). If the first group alone is longer (G3), it sets `cut` to 50 and steps it back while the character at `cut` is a combining mark. If `cut` reaches 0, it sets it back to 50. It returns the first group up to `cut`.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_title_groups.py` | `textkit/__init__.py` `_title_groups` |
| G2 | `tests/test_title_groups.py` | `textkit/__init__.py` `_join_within` |
| G3 | `tests/test_title_groups.py` | `textkit/__init__.py` `_join_within` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
