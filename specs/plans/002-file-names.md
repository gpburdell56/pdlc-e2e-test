# 002-file-names: Safe, unique file names from a Title

<!-- The start of this change's plan, on branch spec/002-file-names. /spec turns this file into the
     plan once the idea is in the spec; /build deletes it when the work is built. -->

**Capability:** `specs/002-file-names/spec.md` (new)
**Idea captured:** 2026-12-19

## Idea

### Problem
A Caller that saves a document under its Title has to make a file name by hand. It has to strip symbols that are unsafe in file names, keep accents consistent, and avoid overwriting a file already in the target folder. A Slug doesn't fit this job: it lowercases the Title and uses hyphens, but a Caller saving files wants to keep the Title's letter case and join words with underscores. `slugify` also never makes names unique (see Non-goals in `specs/001-slugs/spec.md`). Each Caller ends up writing its own rules, so the same Title gets different names and existing files get overwritten.

### Why now
`slugify` already settles how a Title's letters, digits, accents and symbols are read (Runs, NFC, `str.isalnum()`). A file-name form can reuse those rules now that they are fixed and tested, instead of growing a second, different set.

### Who benefits
Callers that store documents as files named after their Titles, and the people who later browse those folders.

### Signals of success
- The same Title and the same Existing names always give the same File name.
- A returned File name never matches an Existing name, ignoring case.
- A Title's accents and symbols are treated exactly as `slugify` treats them. Only the letter case and the joiner differ.
- Callers delete their own file-name cleaning and "does it exist, add a number" loops.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title. The Existing names: the names of the files already in the folder, as a collection of strings the Caller reads itself (textkit does no I/O). Optionally an extension such as `".md"`.
- **Outputs:** one File name: the Title's Runs in their original case, joined by single underscores, plus the extension, plus `_2`, `_3`, … if needed to avoid the Existing names.
- **Edge cases:** no Existing names (first file in the folder); Existing names that already include `Title`, `Title_2` and `Title_3`; an Existing name that differs only in case (`report.md` vs `Report.md`); accents written as one character or as a letter plus a combining accent; a long Title; a Title outside ASCII (`"日本"`); a Title that already contains underscores (`"my_file"`, where the underscore is a separator as in 001 D2).
- **Error states:** a Title with no letters or digits (`""`, `"!!!"`) raises `ValueError` whose message shows the Title, as in 001 AC4, and the Caller falls back to something else.

### Open questions
- **New capability or part of 001-slugs?**
  - Options: a new capability `002-file-names`; or widen 001 (which lists uniqueness as a non-goal).
  - Assumed (headless): a new capability. Its output and its uniqueness rule differ from a Slug's.
- **How the folder's contents arrive.**
  - Options: the Caller passes the Existing names; or textkit lists the folder.
  - Assumed (headless): the Caller passes them as an iterable of strings. Listing a folder is I/O and breaks the constitution's purity principle.
- **Collision suffix.**
  - Options: `_2`, `_3`, …; `(1)`, `(2)`; `-1`.
  - Assumed (headless): `_N` with the smallest N ≥ 2 that is free, placed before the extension (`Report_2.md`).
- **Case and normalization when comparing with Existing names.**
  - Options: exact match; case-insensitive; case-insensitive after NFC.
  - Assumed (headless): compare after NFC and `casefold()`, because common file systems (macOS, Windows) treat names that differ only in case as the same file.
- **Extension.**
  - Options: no extension (stem only); an optional extension argument; parse it from the Title.
  - Assumed (headless): an optional extension argument, default none, appended as given. Whether to validate it (leading dot, safe characters) is left to /spec.
- **Length limit.**
  - Options: the same 50 characters as a Slug; 255 (a common file-system limit, in bytes); no limit.
  - Assumed (headless): the name made from the Title is at most 50 characters, cut back to whole Runs as in 001 AC3. /spec decides whether the `_N` suffix and the extension count toward the limit (assumed: the suffix does, the extension doesn't).
- **Names reserved on some systems** (`CON`, `NUL`, `AUX` on Windows; names that start with a dot).
  - Options: avoid them; ignore them.
  - Assumed (headless): a non-goal for now. A dot can't occur, because only Runs and underscores are used.
- **Glossary entries** (for /spec to propose and confirm):
  - *File name* (domain term): a form of a Title for naming a file, made of the Title's leading Runs in their original case joined by single underscores, with an optional extension and a number suffix that keeps it apart from the Existing names.
  - *Existing names* (domain term): the file names a Caller passes as already taken in the target folder.
  - Assumed (headless): add both, owned by 002-file-names.
- **Build question for /spec:** should the Run-splitting and cutting logic shared with `slugify` become a component in `specs/components/`, or a private helper in `textkit`?
  - Assumed for now: a component (such as `specs/components/runs.md`) with 001-slugs and 002-file-names in its **Used by** list. `.claude/rules/specs.md` requires one when a second capability shares part of another's behaviour, such as how a name is split into Runs and shortened. That also means revising 001-slugs to reference the component instead of stating those rules itself.
