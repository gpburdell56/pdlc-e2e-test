# 002-safe-file-names: Safe, unique file names from a Title

<!-- The start of this change's plan, on branch spec/002-safe-file-names. /spec turns this file into the
     plan once the idea is in the spec; /build deletes it when the work is built. -->

**Capability:** `specs/002-file-names/spec.md` (new)
**Idea captured:** 2026-12-19

## Idea

### Problem
A **Caller** that saves a document under its **Title** needs a file name that is safe on any common file system and doesn't overwrite a file already in the target folder. `slugify` gives a safe **Slug**, but it lowercases the **Title** and joins words with hyphens, so `"Q3 Report"` becomes `"q3-report"`. That loses the case people expect to see in a file name, and `slugify` knows nothing about the files already in the folder. Today each **Caller** writes its own cleaning and collision code, and gets accents, symbols and clashes wrong in different ways.

### Why now
001 Slugs settled one predictable rule for accents and symbols. Applying the same rule to file names now keeps textkit consistent, before Callers write their own versions.

### Who benefits
**Callers** that write documents, exports or attachments to a folder and name each file after its **Title**.

### Signals of success
- The same **Title** and the same existing names always give the same file name.
- The returned name never matches an existing name, even ignoring case.
- Accents and symbols are handled exactly as in `slugify`; only the case and the joiner differ (`"Café Menü!"` gives `"Cafe_Menu"`).

### Domain
- **Actors:** **Caller**.
- **Inputs:** the **Title**; the names already in the folder, which the **Caller** lists itself (textkit does no I/O); optionally an extension such as `".pdf"`.
- **Outputs:** one file name: the **Title**'s ASCII letters (case kept) and digits, with each run of other characters becoming one underscore, plus the extension; if that name is taken, a numeric suffix (`_2`, `_3`, …) before the extension.
- **Edge cases:** no existing names; the base name and several suffixed names already taken; existing names that differ only in case (`"report.pdf"` versus `"Report"`); a long **Title**; a **Title** that is a single very long word; an extension with or without its leading dot; existing names that include names with other extensions.
- **Error states:** a **Title** with no ASCII letters or digits once accents are removed: the **Caller** gets a `ValueError` that shows the **Title**, as `slugify` does, and can choose a fallback.

### Open questions
- New capability, or part of 001 Slugs?
  - Options: a new capability `002-file-names`; widen 001 to cover file names.
  - Assumed (headless): a new capability. The output, case rule and collision handling differ from a **Slug**.
- Does collision checking ignore case?
  - Options: ignore case (safe on macOS and Windows); match case exactly.
  - Assumed (headless): ignore case.
- What form does the suffix take?
  - Options: `_2`, `_3`, … with the lowest free number; `_1` first; `(2)` like desktop file managers.
  - Assumed (headless): `_2` upward, lowest free number, before the extension; `(` and `)` would break the "letters, digits and underscores" rule.
- How is the extension given?
  - Options: a separate optional parameter; part of the **Title**; not supported.
  - Assumed (headless): an optional parameter, with or without the leading dot, kept as given if it is ASCII letters and digits; otherwise /spec decides.
- Length limit?
  - Options: the same 50 characters as a **Slug**, cut between words, with the suffix inside the limit; 255 bytes, the common file-system maximum; no limit.
  - Assumed (headless): at most 50 characters before the extension, including any suffix, cut after the last whole word that fits, like 001 AC4 and D5.
- Windows reserved names (`CON`, `NUL`, `COM1`, …)?
  - Options: add a suffix; treat as taken; out of scope.
  - Assumed (headless): out of scope for now (non-goal); revisit if a **Caller** needs it.
- New glossary terms: **File name** (domain term: the safe name textkit gives for a **Title**) and **Existing name** (domain term: a name the **Caller** says is already in the folder).
  - Assumed (headless): /spec proposes and adds them.
- Build question for /spec: should the accent-folding and separator rule be shared with `slugify`, possibly as a component in `specs/components/`, so the two can't drift apart?
  - Assumed for now: yes, a shared internal helper; /spec decides whether it is a component.
