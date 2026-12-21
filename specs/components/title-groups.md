# Component: Title groups

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git.

## Purpose
Title groups splits a Title into its Groups. A Slug and a File name are both built from the same Groups, so a Title's accents and symbols are handled the same way in both.

## Interface
`_title_groups(title: str) -> list[str]` in `textkit/__init__.py`. It is private to `textkit`: only the capabilities under **Used by** call it. It returns the Title's Groups in their order. The list is empty when the Title has no letters or digits. It raises no errors.

## Guarantees

### G1 — A Title splits into its Groups
- **Given** a Title
- **When** Title groups splits it
- **Then** the Groups are the Title's longest runs of letters and digits, from any script, in their order and with their case unchanged, each keeping the accent marks that follow a letter or digit in it; every other character, including an accent mark that does not follow a letter or digit, separates Groups and is in no Group, and a Title with no letters or digits has no Groups

### G2 — Composed and decomposed accents give the same Groups
- **Given** two Titles that differ only in whether their accented letters are written composed or decomposed
- **When** Title groups splits each
- **Then** both give the same Groups, with each accented letter in composed form wherever Unicode has one

## Decisions
- **D1 — Letters and digits from any script are kept.** Chosen over keeping ASCII letters and digits only, or turning accented letters into ASCII, because a Title with letters then always has a Group and nothing is lost from non-English Titles.
- **D2 — Accent marks stay with their letter.** The Title is put in NFC form (Unicode's composed form) first, and any combining accent mark stays part of the letter or digit before it. Chosen over dropping the marks or treating them as separators, because "Café" must not become "Cafe", and the same Title typed in composed or decomposed form must give the same Groups.
- **D3 — Case is kept.** Chosen over lowercasing here, because a File name keeps the Title's case; a capability that wants lowercase lowers each Group itself.

## Implementation
A letter or digit is a character for which `str.isalnum()` is true; a combining mark is one whose `unicodedata.category` starts with `M`. `_title_groups` puts the Title in NFC form with `unicodedata.normalize`, then splits it into runs. A combining mark joins the current run when the run is not empty; any other character that is not a letter or digit ends the run. It does not check that the argument is a `str`; the type hint says so.

Risk: `str.isalnum()` is true for some characters that are not plain letters or digits, such as `²`. They are kept, as D1 allows.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_title_groups.py` | `textkit/__init__.py` `_title_groups` |
| G2 | `tests/test_title_groups.py` | `textkit/__init__.py` `_title_groups` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
