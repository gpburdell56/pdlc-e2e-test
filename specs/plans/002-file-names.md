# 002-file-names: a safe, unique File Name from a Title

## Goal
A Caller who saves documents needs a name for each file that is readable, works on every common computer and doesn't replace a file already in the folder. The File Name treats accents and symbols exactly as a Slug does, so both use one shared component.

## Context
- **Capability spec:** `specs/002-file-names/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Other capability affected:** `specs/001-slugs/spec.md`, whose shared rules move to the component; what `slugify` returns stays the same for every Title
- **Component specs:** `specs/components/title-joiner.md`
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- specs/plans/002-file-names.md` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** none

## Acceptance criteria

Component Title Joiner:
- **G1 — Letters and digits are kept as they are** (added)
- **G2 — Everything else becomes a single separator** (added)
- **G3 — Letters of every language are kept** (added)
- **G4 — A Title with no letters or digits gives an empty result** (added)
- **G5 — The result keeps to the length limit** (added)

Capability 002-file-names:
- **AC1 — The Title's letter case is kept and underscores join its parts** (added)
- **AC2 — A File Name has at most 50 characters before its number** (added)
- **AC3 — A Title with no letters or digits is refused** (added)
- **AC4 — A taken name gets the lowest free number** (added)
- **AC5 — Letter case and the way accents are stored don't make a name free** (added)
- **AC6 — A name that Windows reserves counts as taken** (added)
- **AC7 — A folder that can't be read gives an error** (added)

Capability 001-slugs. For each, `slugify` gets the behaviour from `join_title` instead of its own code. The tests in `tests/test_slugify.py` stay as they are and must keep passing:
- **AC1 — Letters and digits are kept in lower case** (changed): `slugify` puts the Title in lower case, then calls `join_title`; no test changes
- **AC2 — The separator is a hyphen** (changed): `slugify` passes `-`; no test changes
- **AC3 — Lower case applies to the letters of every language** (changed): `slugify` keeps lower case before the call; no test changes
- **AC4 — A Title with no letters or digits is refused** (changed): `slugify` raises the same error when `join_title` gives an empty result; no test changes
- **AC5 — A Slug has at most 50 characters** (changed): `slugify` passes `MAX_SLUG_LENGTH`; no test changes

## Decisions

Component Title Joiner. D1 to D6 come from 001-slugs, where they were D1, D2, D3, D6, D7 and D8; the choices are the same:
- **D1 — Keep the letters of every language**
- **D2 — An apostrophe becomes a separator**
- **D3 — What counts as a letter or digit**
- **D4 — Cut at a separator**
- **D5 — Cut at exactly the limit when there is no separator**
- **D6 — The limit counts characters**
- **D7 — The letter case is the using capability's choice** (added)

Capability 002-file-names, all added:
- **D1 — The function and its parameters**
- **D2 — No extension**
- **D3 — An extension starts at the first dot**
- **D4 — The form of the number**
- **D5 — Names that count as the same**
- **D6 — Names that Windows reserves**
- **D7 — The limit and the number**
- **D8 — `ValueError` for a Title with no letters or digits**
- **D9 — `OSError` for a folder that can't be read**
- **D10 — The function only reads the folder**

Capability 001-slugs, unchanged:
- **D4 — The function and its parameter**
- **D5 — `ValueError` for a Title with no letters or digits**
- **D9 — The limit is always 50**
- **D10 — The error message gives the reason**

## Where to work

`slugify` in `textkit/__init__.py` holds the code that moves: the loop and the cut go to `join_title` in the new module `textkit/title_joiner.py`, with the separator and the limit as parameters. The Implementation sections of the three specs give the steps. Tests use `unittest`, one class per function, with the id in each test's name, as in `tests/test_slugify.py` (`test_ac1_…`, and `test_g1_…` for the component). Tests that need a folder make one with `tempfile.TemporaryDirectory`.

| AC | Test location | Code |
| --- | --- | --- |
| Title Joiner G1 to G5 | `tests/test_title_joiner.py` (to create) | `join_title` in `textkit/title_joiner.py` (to create) |
| 001-slugs AC1 to AC5 | `tests/test_slugify.py` (as it is) | `slugify` in `textkit/__init__.py` |
| 002-file-names AC1 to AC7 | `tests/test_file_name.py` (to create) | `file_name` in `textkit/__init__.py` (to create) |

## How to work
- **Run the tests:** `python3 -m unittest`
- **Lint / typecheck:** none configured
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a line in `specs/findings.md`, not a fix in this change.

## Tasks
- [ ] (Title Joiner G1, G2, G3, G4) Add `join_title` with its tests: letters and digits in their own letter case, a separator for each run of other characters, letters of every language, an empty result
- [ ] (Title Joiner G5) Add the length limit to `join_title`, with tests for a cut at a separator, a separator just past the limit, and no separator to cut at
- [ ] (001-slugs AC1, AC2, AC3, AC4, AC5) Make `slugify` use `join_title` and remove its own loop and cut, with `tests/test_slugify.py` unchanged and passing
- [ ] (002-file-names AC1, AC2, AC3) Add `file_name` with its tests for an empty folder: letter case, underscores, the length limit, the refused Title
- [ ] (002-file-names AC4, AC5, AC7) Read the folder and add the number, with tests for files with and without an extension, a subfolder, several taken numbers, a long Title with a number, letter case, stored accents, and a folder that is missing or is a file
- [ ] (002-file-names AC6) Count the names that Windows reserves as taken, with tests for each kind of name, in capitals and lower case, and for `COM²`
- [ ] (Title Joiner G2, G3) In `specs/findings.md`, change the start of two lines from `001-slugs:` to `component title-joiner:`, because the rules they are about move there: the line about an invisible character and the line about combining marks. The problems stay open

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] Each line of `specs/findings.md` under **Fixes findings** is deleted from it
- [ ] The acceptance review is done and its BLOCKERs are fixed

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, and a `Closes` line for the issue above, if any. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
- Any change to what `slugify` returns or to its error message
- Fixing the open lines of `specs/findings.md`: invisible characters, combining marks after a digit, and the wording of the user journey in 001-slugs
- Adding an extension, creating the file, or holding the name against other programs (Non-goals of 002-file-names)
