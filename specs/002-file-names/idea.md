## 2026-12-19 — Safe, unique file names from a Title

### Problem
A Caller that saves a document to disk, such as an export or a download, has to turn its Title into a file name. That name must be safe on every common file system and must not overwrite a file already in the target folder. `slugify` is the closest tool, but it lower-cases the Title and joins groups with hyphens, so `"Q3 Report"` becomes `"q3-report"` instead of the more readable `"Q3_Report"`, and it doesn't avoid clashes (its spec lists uniqueness as a non-goal). So Callers write their own code: they repeat the accent and symbol handling, handle the edge cases differently, and sometimes overwrite files silently. *(Assumed (headless))*

### Why now
`slugify` (001-slugs) has just settled how accents, apostrophes and symbols are handled. Reusing those rules now means file names and Slugs made from the same Title stay consistent and don't drift apart. *(Assumed (headless))*

### Who benefits
Caller developers that write documents to a folder, and the people who later browse that folder and see readable, case-preserving names. *(Assumed (headless))*

### Signals of success
- The same Title, extension and set of Existing names always give the same file name.
- The name returned never matches an Existing name, even when the only difference is letter case.
- `"Café Menu: 2026!"` gives `"Cafe_Menu_2026"`: the letters and digits match what `slugify` keeps, with case kept and underscores in place of hyphens.
- Callers delete their own file-name code and use `textkit` instead.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title; optionally an extension such as `".md"`; the Existing names in the target folder, which the Caller reads itself (`textkit` does no I/O). *(Assumed (headless))*
- **Outputs:** one `str` file name: the Title's ASCII letters (case kept) and digits, grouped as `slugify` groups them, joined by single underscores, plus the extension if one was given, and changed only as much as it takes to differ from every Existing name.
- **Edge cases:** no Existing names (first use) gives the plain name; the plain name is taken, so a number is added (`Report_2.md`, then `Report_3.md`); a name that is taken in a different case (`report.md` vs `Report.md`) counts as taken; Existing names that contain duplicates or unrelated files; a Title that already ends in a number, such as `"Report 2"`; a very long Title; a Title made only of accented letters; Existing names given as any iterable (list, set, generator).
- **Error states:** the Title has no usable ASCII letters or digits → `ValueError` naming the Title, the same as `slugify` (AC4 of 001-slugs); an extension that isn't safe on its own (e.g. contains `/`) → the Caller gets an error instead of an unsafe name. *(Assumed (headless))*

### Open questions
- **Separate capability or part of 001-slugs?**
  - Options: new capability 002-file-names; add it to 001-slugs.
  - Assumed for now: a new capability. A file name isn't a Slug (it keeps case and uses underscores), and 001's non-goals exclude uniqueness and other separators. *(Assumed (headless))*
- **How does the Caller describe the folder?**
  - Options: the Caller passes the Existing names (pure); `textkit` lists a directory path itself.
  - Assumed for now: the Caller passes the Existing names, as the constitution's *Pure functions* principle requires. Choosing a name and creating the file can race; that is the Caller's concern. *(Assumed (headless))*
- **Format of the number added on a clash.**
  - Options: `Report_2`, `Report (2)`, `Report-2`, `Report_1`-based.
  - Assumed for now: `_N` before the extension, with N the smallest whole number from 2 up that is free. *(Assumed (headless))*
- **Is a clash case-insensitive?**
  - Options: case-insensitive; exact match only; a parameter.
  - Assumed for now: case-insensitive, because macOS and Windows treat `Report.md` and `report.md` as the same file. *(Assumed (headless))*
- **Extension handling.**
  - Options: a separate `extension` argument, with or without the leading dot; part of the Title; none.
  - Assumed for now: an optional keyword argument, given with its dot (`".md"`), used as given and checked against the full name. Whether to validate or clean it is left to /spec. *(Assumed (headless))*
- **Length limit.**
  - Options: no limit; an optional maximum length like `slugify`'s; a fixed 255.
  - Assumed for now: an optional maximum length covering the whole name, including the `_N` suffix and the extension, that cuts at whole groups as 001-slugs does. *(Assumed (headless))*
- **Names reserved by Windows** (`CON`, `PRN`, `AUX`, `NUL`, `COM1`…, `LPT1`…).
  - Options: treat them as taken; ignore them; raise.
  - Assumed for now: treat them as taken, so `"Con"` gives `"Con_2"`. *(Assumed (headless))*
- **Shared folding rules (build question).** Should `slugify` and the new function share one folding step, possibly as a component in `specs/components/`? Left to /spec.
- **New glossary terms for /spec to propose:** *File name* (domain term: a non-empty `str` of ASCII letters, case kept, and digits, in groups joined by single underscores, made from a Title, optionally followed by an extension) and *Existing names* (domain term: the file names already in the folder the Caller will write to, as the Caller passes them). *(Assumed (headless))*
- **Function name and signature (build question).** For example `safe_filename(title, *, existing=(), extension="", max_length=None)`. Left to /spec.
