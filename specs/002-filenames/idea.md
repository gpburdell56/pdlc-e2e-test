## 2026-12-18 — Safe, unique file name from a Title

### Problem
A *Library user* who saves a document under its *Title* has to turn that *Title* into a file name by hand. A raw *Title* such as `"Q3 Report: Café/Bar?"` has characters that are unsafe or invalid on common file systems (`/`, `:`, `?`). Accents behave differently from one system to another. And a second document with the same *Title* silently overwrites the first. `slugify` solves the character problem for URLs, but it lowercases everything, uses hyphens, and by design (001 D6) never avoids clashes. So it doesn't fit file names that people read in a folder listing.

### Why now
`slugify` (001) already settles how accents and symbols are cleaned. A file-name variant can reuse those rules now, while they are fresh, instead of each *Library user* writing their own slightly different cleaner and overwrite check.

### Who benefits
*Library users* who write documents to disk: export tools, note and report generators, and scripts that save one file per *Title*.

### Signals of success
- The same *Title* and the same *Existing file names* always give the same file name.
- A file name never matches one in *Existing file names*, even if only the letter case differs, so nothing is overwritten.
- Accents and symbols are handled exactly as `slugify` handles them. Only the case and the joining character differ: `"Café: Hello, World!"` gives `Cafe_Hello_World`.
- *Library users* stop writing their own "add `_2` if it exists" loops.

### Domain
- **Actors:** *Library user*.
- **Inputs:** a *Title* (str); the *Existing file names* already in the target folder, which the *Library user* reads from disk themselves (functions are pure, per the constitution); optionally an extension such as `.md`.
- **Outputs:** a *File name*: ASCII letters and digits in the *Title*'s own case, with runs joined by single underscores, plus the extension if one was given. It doesn't match any of the *Existing file names*.
- **Edge cases:** the name is free (no suffix added); the name is taken, so `_2`, `_3`… are tried and the first free one is used; the *Existing file names* hold the same name in a different case (`report.md` vs `Report.md`), which counts as taken; no *Existing file names* given (first use); a very long *Title* is shortened between words, with room left for any suffix; `"Straße"` gives `Strasse` and `"STRASSE"`-style capital `ẞ` gives `SS`; letters with no ASCII form (`日本`) separate words, as in `slugify`; a *Title* that already ends in `_2`; the *Existing file names* include names with other extensions.
- **Error states:** a *Title* with no letters or digits that can appear (`""`, `"!!!"`, `"日本"`) raises `ValueError` showing the *Title*, as `slugify` AC4 does. The *Library user* picks their own fallback. A *Title* that is not a str raises `TypeError` naming the type.

### Open questions
- **Glossary terms** (to confirm in /spec):
  - Options: add *File name* (domain term: a name for a file made from a *Title*, made of ASCII letters and digits in the *Title*'s case, in runs joined by single underscores, plus an optional extension) and *Existing file names* (domain term: the names already in the folder a *File name* is made for, as given by the *Library user*); or reuse *Slug* with a variant.
  - Assumed for now: add both new terms. Don't reuse *Slug*, because its definition says lowercase and hyphens. *(Assumed (headless))*
- **How collisions are detected**
  - Options: the *Library user* passes *Existing file names*; or the function lists a folder path itself.
  - Assumed for now: the *Library user* passes the names. Reading a folder is I/O and breaks the "every public function is pure" principle. *(Assumed (headless))*
- **Clash suffix and comparison**
  - Options: `_2`, `_3`… vs `_1`, `_2`… vs ` (2)`; compare case-sensitively or case-insensitively.
  - Assumed for now: `_2`, `_3`…, first free one wins; compare without regard to case (casefold), because macOS and Windows treat `Report.md` and `report.md` as the same file. *(Assumed (headless))*
- **Extension handling**
  - Options: an `extension` argument kept out of the cleaning; or no extension support (the *Library user* appends it); or split the extension off the *Title*.
  - Assumed for now: an optional extension argument, appended as given after the cleaned name and any suffix. Comparisons with *Existing file names* use the full name, extension included. *(Assumed (headless))*
- **Length limit**
  - Options: the same default as `slugify` (50) with `max_length`; a larger default (for example 100, well under the common 255-byte limit); no limit.
  - Assumed for now: follow `slugify`: a default cap of 50 characters for the whole *File name* (suffix and extension included), cut only between words, with `max_length` to change it or `None` to turn it off. *(Assumed (headless))*
- **Reserved names** such as `CON`, `NUL` or `COM1` on Windows
  - Options: ignore them; treat them as taken, giving `CON_2`; raise an error.
  - Assumed for now: treat them as taken, so the result is always safe to save on Windows. *(Assumed (headless))*
- **Build questions for /spec:** whether to share the accent and symbol cleaning with `slugify` (a component), or copy it; where the function lives and what it is called (for example `safe_filename`); what type the *Existing file names* argument accepts (any iterable of str?).
