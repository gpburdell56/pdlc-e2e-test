# 002-file-names: a safe, free File Name from a Document Title

## Goal
A Caller who saves documents needs a readable name for each file that works on common systems and doesn't replace a file already in the folder. The rules for accents, symbols and length are the ones Slugs have, so they move into a component that both capabilities use; what `slugify` returns and raises stays exactly the same.

## Context
- **Capability specs:** `specs/002-file-names/spec.md` and, as the component's other user, `specs/001-slugs/spec.md` on this branch (the specs win if they and this plan ever disagree)
- **Component specs:** `specs/components/text-cleaner.md`, added by this change
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/002-file-names.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria
**002-file-names**
- **AC1 — The letter case is kept** (added)
- **AC2 — Underscores join the parts** (added)
- **AC3 — A File Name is not taken in the folder** (added)
- **AC4 — A number makes a taken name free** (added)
- **AC5 — A name that Windows reserves is never given** (added)
- **AC6 — A Document Title that can't be cleaned is refused** (added)

**Text Cleaner** (its behaviour is what `slugify` has, except that letter case and separator are up to the capability)
- **G1 — Letters and digits are kept as they are** (added)
- **G2 — Everything else becomes single separators** (added)
- **G3 — How an accented letter is stored makes no difference** (added)
- **G4 — Apostrophes are left out** (added)
- **G5 — The result has at most 50 characters and never part of a Word** (added)
- **G6 — A text with no letters or digits is refused** (added)
- **G7 — A text whose first Word is too long is refused** (added)

**001-slugs** (no visible behaviour changes)
- **AC1 — A Slug is in lower case** (changed): the rest of it is in G1; the code lowers the Title, then uses the component; tests of the moved part get the component's id
- **AC2 — Hyphens join the parts** (changed): the rest of it is in G2; the code passes a hyphen as the separator; tests of the moved part get the component's id
- **AC3 — How an accented letter is stored makes no difference** (removed): is G3; its tests get the ids in the table of renames
- **AC4 — Apostrophes are left out** (removed): is G4; its tests get that id
- **AC5 — A Title with no letters or digits is refused** (changed): relies on G6; message and test stay as they are
- **AC6 — A Slug has at most 50 characters and never part of a Word** (removed): is G5; its tests get that id
- **AC7 — A Title whose first Word is too long is refused** (changed): relies on G7; message and tests stay as they are

## Decisions
- **002 D1 — The Caller passes in the names that are in the folder**
- **002 D2 — The names are always asked for**
- **002 D3 — No extension, and taken whatever the extension**
- **002 D4 — The extension starts at the first full stop**
- **002 D5 — Letter case and stored form don't tell names apart**
- **002 D6 — The number starts at 2 and follows an underscore**
- **002 D7 — The number comes on top of the 50 characters**
- **002 D8 — A reserved name gets a number, on every system**
- **002 D9 — The function is called `file_name`**
- **Text Cleaner D1 to D10**: moved from 001, where they were D1, D2, D3, D5, D7, D8, D9, D10, D11 and D12, in that order; the choices are the same
- **001 D4 — The separator is a hyphen**, **D6 — The function is called `slugify`** and **D13 — Only the message in AC5 has the fixed start**: unchanged

## Where to work
All code is in `textkit/__init__.py`.

- **`_clean_text(text: str, separator: str) -> str`** is the Text Cleaner. Move the body of `slugify` into it, without the `lower()`: leave out apostrophes, `unicodedata.normalize("NFC", …)`, then add one Word at a time. `_slug_part` becomes `_clean_word(word, separator)`, and `_MAX_SLUG_LENGTH` becomes `_MAX_CLEAN_LENGTH`.
- **Refusals:** two private subclasses of `ValueError`, `_NoLettersOrDigits` (G6) and `_FirstWordTooLong` (G7), so that a capability can tell them apart and write its own message.
- **`slugify(title)`** calls `_clean_text(title.lower(), "-")`: lower case first, because some letter and accent pairs are one character only in lower case (keep that comment). It catches each refusal and raises a plain `ValueError` with the message it has today, `from None`.
- **`file_name(title: str, existing_names: Iterable[str]) -> str`** (`Iterable` from `collections.abc`; one-line docstring) calls `_clean_text(title, "_")`, turns either refusal into a plain `ValueError` that gives the reason, `from None`, then tries the name itself, `<name>_2`, `<name>_3`… until one isn't taken.
  - Compare names by a key: `unicodedata.normalize("NFD", name).casefold()`, normalised to NFD again. Go through `existing_names` once and make a set of the keys of `name.split(".", 1)[0]`, since the Caller may pass an iterator.
  - Put the keys of the reserved names in the same set: one check then does both AC3 and AC5. A name with a number is never a reserved one, because it has an underscore.

Tests to rename in `tests/test_slugify.py`; leave what they assert as it is. Only the prefix in the name changes:

| Test today | Prefix it gets |
| --- | --- |
| `test_001_ac1_ac2_keeps_digits` | `test_text_cleaner_g1_g2_` |
| `test_001_ac1_keeps_letters_of_other_scripts`, `…_keeps_vowel_signs`, `…_keeps_superscript_digit` | `test_text_cleaner_g1_` |
| `test_001_ac2_…` (all five) | `test_text_cleaner_g2_` |
| `test_001_ac3_gives_one_slug_for_both_stored_forms` | `test_text_cleaner_g3_` |
| `test_001_ac3_joins_accent_that_fits_only_the_lower_case_letter` | `test_001_ac1_` |
| `test_001_ac4_…` (both) | `test_text_cleaner_g4_` |
| `test_001_ac6_ac2_drops_last_word_of_slug_of_51_characters` | `test_text_cleaner_g5_g2_` |
| the other `test_001_ac6_…` (all nine) | `test_text_cleaner_g5_` |

The other tests keep their names.

| AC | Test location | Code |
| --- | --- | --- |
| Text Cleaner G1–G5 | renamed tests in `tests/test_slugify.py`; letter case and separator in `tests/test_text_cleaner.py` | `_clean_text`, `_clean_word` |
| Text Cleaner G6, G7 | `tests/test_text_cleaner.py` | `_clean_text` |
| 001 AC1, AC2, AC5, AC7 | `tests/test_slugify.py` | `slugify` |
| 002 AC1–AC6 | `tests/test_file_name.py` | `file_name` |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. Change no spec. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [x] (Text Cleaner G1, G2, G3, G4, G5, G6, G7) In `tests/test_text_cleaner.py`, test `_clean_text` directly: it keeps letter case (G1), uses the separator it is given (G2), and refuses each kind of text with its own error (G6, G7). Then move the code out of `slugify`.
- [x] (001 AC1, AC2, AC5, AC7; Text Cleaner G1, G2, G3, G4, G5) `slugify` uses `_clean_text`, and every test in `tests/test_slugify.py` passes with its assertions untouched. Then rename the tests as the table says.
- [x] (002 AC1, AC2) `file_name` gives the cleaned Document Title with its letter case and underscores, such as the example in the journey, with accents and with a long Document Title.
- [x] (002 AC6) `file_name` refuses both kinds of Document Title, each with its reason in the message.
- [ ] (002 AC3, AC4) A taken name gets the smallest free number: no names at all, the same name with no extension, one or two extensions, a different letter case, the other stored form of an accent, `_2` taken as well, a gap in the numbers, a name of 50 characters, a hidden file such as ".gitignore", which takes nothing, and names passed as an iterator.
- [ ] (002 AC5, AC4) A reserved name gets a number, in any letter case, `COM¹` included; "Con" with "con_2.txt" in the folder gives "Con_3"; "Console" and "COM10" stay as they are.

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Reading a folder, creating files, or handling extensions (002 Non-goals).
- Any change to what `slugify` returns or to its messages.
- `word_count`, and the `apm.yml` line in `specs/findings.md`.
