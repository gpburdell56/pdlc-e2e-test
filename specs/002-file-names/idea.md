<!-- Assumed (headless): nobody could answer the domain interview; every answer below is the recommended one. Review in the pull request. -->

## 2026-12-18 — Safe, unique file names from a Title

### Problem
A Caller that saves documents to disk needs a file name for each one, made from its Title. `slugify` handles accents and symbols, but it lowercases the Title and joins words with hyphens, so `"Q3 Report"` becomes `"q3-report"` and loses the Title's case. It also leaves uniqueness to the Caller, so each Caller writes its own loop to avoid overwriting a file that is already in the folder (`Report.pdf`, `Report_2.pdf`, …). Those loops differ from Caller to Caller and often miss case-insensitive clashes (`report.pdf` against `Report.pdf` on macOS and Windows).

### Why now
`slugify` (001-slugs) has just settled how textkit treats accents and symbols. File names are the next most common use of Titles, and they can reuse those rules now, before Callers start writing their own variants.

### Who benefits
- **Caller**: gets a safe file name that keeps the Title's case and is unique in the folder, with no code of its own.
- The people who read those files: names keep the Title's case and stay readable (`Creme_Brulee_Recipe.pdf`).

### Signals of success
- The same Title, extension and Existing names always give the same file name.
- The file name returned is never one of the Existing names, compared without regard to case.
- A Caller can replace its own clean-up and collision loop with one call.

### Domain
- **Actors:** Caller (Python code that imports textkit).
- **Inputs:** a Title (`str`); the Existing names, i.e. the file names already in the target folder (the Caller lists the folder, since textkit does no I/O); an optional extension (e.g. `".pdf"`).
- **Outputs:** a file name (`str`): a stem of the Title's ASCII letters and digits, case kept, runs joined by single underscores, plus the extension. If that name is taken, `_2`, `_3`, … (the lowest free number) goes before the extension.
- **Character rules:** as in 001-slugs: accented letters lose their accents (`"Crème Brûlée"` → `"Creme_Brulee"`); every other character, apostrophes and non-ASCII characters with no ASCII form included, separates words (`"Don't Panic!"` → `"Don_t_Panic"`); no underscore at the start or end.
- **Edge cases:** no Existing names (empty collection; first file in the folder); the plain name and `_2` both taken → `_3`; a Title that already ends in a number (`"Report 2"` → `"Report_2"`, or `"Report_2_2"` if that is taken); Existing names that differ only in case; Existing names with other extensions (`Report.txt` doesn't block `Report.pdf`); a very long Title; many Existing names.
- **Error states:** a Title with no letters or digits that can go in a file name (`""`, `"!!!"`, `"日本語"`) → ValueError that shows the Title, as `slugify` does; a Title or Existing names of the wrong type → TypeError that names the type; a malformed extension → ValueError (exact rules for /spec).

### Open questions
- How does the Caller give the folder's contents?
  - Options: a collection of Existing names (`str`); a folder path that textkit lists itself (needs a constitution change, since public functions do no I/O); a callback `is_taken(name) -> bool`.
  - Assumed for now: a collection of Existing names (any iterable of `str`).
- Are names compared without regard to case?
  - Options: always without regard to case; always with case; a Caller option.
  - Assumed for now: always without regard to case, because the result is then safe on every common filesystem.
- What does the extension look like, and is it cleaned?
  - Options: given with or without the leading dot; kept exactly as given; cleaned with the same character rules; no extension parameter (the Caller adds it).
  - Assumed for now: an optional `extension` with or without a leading dot, made of ASCII letters and digits only; anything else is a ValueError. The extension's case is kept.
- Is there a length limit, and what counts toward it?
  - Options: none; 50 characters like Slugs; 255 (the common filesystem limit); a Caller-set `max_length`.
  - Assumed for now: as in 001-slugs: `max_length` 50 by default, `None` for no limit, cut between parts. The whole file name, suffix and extension included, must fit within it.
- Windows reserved names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`)?
  - Options: ignore them; treat them as taken, so a suffix is added (`"Con"` → `"Con_2"`); raise an error.
  - Assumed for now: treat them as taken, compared without regard to case.
- Glossary entries to propose in /spec:
  - Options: *File name* (domain term: a stem plus an optional extension), *File name stem* (domain term: ASCII letters and digits in runs joined by single underscores, case kept), *Existing names* (domain term: the file names a Caller says are already in the target folder).
  - Assumed for now: add all three.
- Build questions for /spec: whether `slugify` and the new function share the character clean-up as one component; the function's name and module (e.g. `safe_filename` in `textkit/filename.py`).
  - Assumed for now: a shared private helper inside textkit, not a glossary component; `textkit.safe_filename`.
