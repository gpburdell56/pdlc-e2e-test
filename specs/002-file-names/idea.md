<!-- Assumed (headless): nobody could answer the domain interview; every answer below is the recommended one. Review in the pull request. -->

## 2026-12-18 — Safe, unique file names from a Title

### Problem
A Caller that saves documents, such as exports, reports or downloads, has to name each file from a Title like `"Crème Brûlée: Q3 Report"`. Today `textkit` can only turn a Title into a Slug. A Slug is lowercase and hyphenated, and it is made to go in a URL, not to be a readable file name. It also does nothing about names that already exist. So each Caller writes its own code for this: removing accents and symbols, keeping capitals, and finding a free name. That code differs from Caller to Caller, and when it's wrong a new file silently overwrites an existing one.

### Why now
`slugify` already settles how accents and symbols are handled (001-slugs, D1 and D3). File names are the next place Callers need those same rules. Writing the rules once now keeps the two consistent and stops each Caller from rewriting them.

### Who benefits
- **Caller:** gets a file name that is safe on common file systems and doesn't clash with existing files, with no code of its own.
- The people who later see those files get readable names that keep the Title's capitals, like `Creme_Brulee_Q3_Report.pdf`.

### Signals of success
- The same Title, extension and existing names always give the same file name.
- The file name returned never matches an existing name, ignoring case.
- A Title gives the same words in its file name as in its Slug, with the same accents and symbols removed. Only the letter case and the joining character differ (`Creme_Brulee` vs `creme-brulee`).

### Domain
- **Actors:** Caller.
- **Inputs:** a Title (`str`); an optional extension such as `".pdf"`; the names of the files already in the target folder, as a collection of `str`. The Caller reads the folder itself, so textkit does no I/O.
- **Outputs:** a File name (`str`): the Title's ASCII letters and digits with their case kept, each run of other characters replaced by a single underscore and none at the start or end, then the extension. If that name is taken, `_2`, `_3`, … goes before the extension, using the lowest number that is free.
- **Edge cases:** an empty collection of existing names (first file in a folder); existing names that differ only in case (`report.pdf` vs `Report.pdf` count as the same); `Report.pdf`, `Report_2.pdf` and `Report_3.pdf` all taken, so the result is `Report_4.pdf`; a Title that already ends in `_2`; accented and compatibility characters (`é` → `e`, `ﬁ` → `fi`); non-Latin characters acting as separators (`"a日b"` → `a_b`); a very long Title; no extension given.
- **Error states:** a Title with no letters or digits that can make a name (`""`, `"!!!"`, `"日本語"`) raises ValueError and shows the Title, as `slugify` does. A Title or existing names that aren't `str` raise TypeError and name the type. A malformed extension (no leading dot, holds a separator) raises ValueError.

### Open questions
- **New glossary terms.** `/spec` proposes them for confirmation.
  - Options: **File name** (domain term: a non-empty `str` of ASCII letters, digits and single underscores, with an optional extension, safe on common file systems); **Existing names** (domain term: the file names a Caller says are already taken in the target folder); or reuse Slug with a qualifier.
  - Assumed for now: add **File name** and **Existing names** as new domain terms.
- **Shared character rules.** Should the "plain ASCII form, other characters separate words" rule become a component in `specs/components/` that both 001-slugs and this capability use? (A build question.)
  - Options: a shared component that both use; copy the rule into this spec.
  - Assumed for now: a shared component, so the two can't drift apart.
- **Length limit.**
  - Options: a default limit with a `max_length` the Caller can change, as `slugify` has; a fixed 255-byte file system limit; no limit.
  - Assumed for now: a default of 100 characters for the whole File name, counting the suffix and extension, with `max_length` (or `None` for no limit). The stem is cut between words, the same way Slugs are cut, so the suffix and extension always fit.
- **Windows reserved names** (`CON`, `PRN`, `AUX`, `NUL`, `COM1`…`LPT9`, in any case).
  - Options: treat them as taken, so they get a suffix (`CON_2`); add a prefix; ignore them.
  - Assumed for now: treat them as taken.
- **Function name and arguments.**
  - Options: `safe_filename(title, existing=(), extension="")`; `unique_filename(...)`; two functions, one that makes the name and one that makes it unique.
  - Assumed for now: one function, `safe_filename`, whose existing names and extension are optional.
- **Extension case and checks.**
  - Options: keep it as given; lowercase it; apply the File name character rules to it.
  - Assumed for now: keep it as given. It must start with `.`, followed by ASCII letters and digits only, otherwise ValueError.
