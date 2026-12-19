<!-- Assumed (headless): nobody could answer the domain interview; every answer below is the recommended one. Review in the pull request. -->

## 2026-12-18 — Safe, unique file names from a Title

### Problem
A Caller that saves a document under its Title needs a file name that is safe on every common file system, still reads like the Title, and doesn't overwrite a file already in the folder. `slugify` handles accents and symbols, but it lowercases, joins with hyphens and does nothing about collisions (001's Non-goals). So each Caller writes its own cleanup and numbering loop. Those loops disagree on accents, miss case-only clashes (`Report.pdf` vs `report.pdf` on macOS and Windows), and sometimes overwrite files.

### Why now
`slugify` now settles how accents and symbols are handled (001 D1, D3). A file-name function can reuse those rules now, before Callers write their own rules that differ.

### Who benefits
Callers that store documents, exports or uploads as files named after a Title.

### Signals of success
- A Caller gets a readable, safe and unique file name in one call, with no cleanup or numbering code of its own.
- The same Title and the same existing file names always give the same file name.
- The file name it returns never matches an existing one, letter case ignored.
- Accents and symbols come out exactly as in the Title's Slug, apart from letter case and the joining character (`"Crème Brûlée!"` → `Creme_Brulee`; its Slug is `creme-brulee`).

### Domain
- **Actors:** Caller.
- **Inputs:** a Title (`str`); the names of the files already in the target folder, as a collection of `str` the Caller has read itself (no I/O, per the constitution); optionally an extension such as `".pdf"`.
- **Outputs:** a file name (`str`): the Title's ASCII letters and digits with letter case kept, runs of other characters replaced by a single `_`, no `_` at the start or end, plus the extension. If that name is already taken (letter case ignored), the first free `_2`, `_3`, … is added before the extension.
- **Edge cases:** no existing file names (first file in an empty folder); many collisions (`Report`, `Report_2`, … `Report_40`); a Title that already ends in a number (`"Report 2"` → `Report_2`, which may itself be taken); existing names that differ only in letter case; a Title with only accented letters (`"Été"` → `Ete`); a very long Title; a Title that gives a reserved device name (`"CON"`, `"nul"`); an extension that is empty or has no leading dot.
- **Error states:** the Title has no ASCII letter or digit once accents are removed (`""`, `"!!!"`, `"日本語"`): ValueError showing the Title, as in 001 AC3. The Title, an existing name or the extension isn't a `str`: TypeError naming the type it got. The extension is unsafe (holds `/`, a space, or other symbols): ValueError.

### Open questions
- Proposed glossary entries for `/spec` to confirm:
  - **File name** (domain term): a non-empty `str` of ASCII letters and digits in runs joined by single underscores, with no underscore at the start or end, optionally followed by an extension.
  - **Taken name** (domain term): a file name the Caller says is already in the target folder.
  - **Extension** (domain term): a `.` followed by ASCII letters and digits, added to the end of a File name.
  - Options: these names; or "Existing name" instead of "Taken name".
  - Assumed for now: the names above.
- Is there a length limit, and what does it count?
  - Options: no limit; a default limit like slugify's 50, cut between parts, that the Caller can change or turn off; a fixed limit based on file systems (255 bytes).
  - Assumed for now: a `max_length` like slugify's (default 50, `None` turns it off). It counts the whole file name, suffix and extension included, and the cut keeps room for the suffix.
- Reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, letter case ignored)?
  - Options: ignore them; treat them as taken, so they get `_2`; raise ValueError.
  - Assumed for now: treat them as taken.
- Is the extension checked for collisions, and what letter case does it keep?
  - Options: compare the full name, extension included; compare only the part before the extension.
  - Assumed for now: compare the full name, letter case ignored; the extension is added as given.
- Collision suffix format.
  - Options: `_2`, `_3`, … ; `_1`, `_2`, … ; `(2)`.
  - Assumed for now: `_2` onward, the first free number, so a run of underscore-joined parts stays a valid File name.
- Build questions for `/spec`: should the accent-and-symbol rules be a shared component used by both `slugify` and this function (`specs/components/`)? Which module and function name (e.g. `textkit/filename.py`, `safe_filename`)?
  - Assumed for now: one shared component for the ASCII-folding step, so the two functions can't drift apart.
- Non-goal to confirm: avoiding a race when two Callers choose a name for the same folder at once. The function does no I/O, so the Caller creates the file and handles that case.
  - Assumed for now: non-goal.
