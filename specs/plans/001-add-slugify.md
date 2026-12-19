# 001-add-slugify: Turn a title into a URL slug

<!-- The start of this change's plan, on branch spec/001-add-slugify. /spec turns this file into the
     plan once the idea is in the spec; /build deletes it when the work is built. -->

**Capability:** `specs/001-slugs/spec.md` (new)
**Idea captured:** 2026-12-19

## Idea

### Problem
A **Caller** who wants a URL path segment from a human-readable title (a blog post, a page heading) has to write their own lowercase-and-replace regex. Each one differs on punctuation, repeated spaces, accents and leading/trailing dashes, and most quietly return an empty string for a title like `"!!!"`, which then produces a broken URL.

### Why now
textkit has one function (`word_count`); slugging is the next most common small text chore, and a pure, dependency-free version fits the project's principles.

### Who benefits
Callers that build URLs, file names or anchors from titles.

### Signals of success
- The same title always gives the same slug, containing only lowercase ASCII letters, digits and single hyphens.
- A title that can't give a usable slug fails loudly with `ValueError` instead of returning an empty string.

### Domain
- **Actors:** **Caller** (Assumed (headless)).
- **Inputs:** a title, a **Text** the Caller passes, e.g. `"Hello, World!"`.
- **Outputs:** the slug, e.g. `"hello-world"`: lowercase ASCII letters and digits, with each run of other characters between them replaced by one hyphen; no leading or trailing hyphen (Assumed (headless)).
- **Edge cases:** repeated spaces or punctuation (`"a  --  b"` → `"a-b"`); leading/trailing punctuation (`"--Hi--"` → `"hi"`); digits only (`"2026"` → `"2026"`); accented letters (`"Café"` → `"cafe"`, see Open questions); a title already a slug is returned unchanged (Assumed (headless)).
- **Error states:** a title with no letters or digits — empty, whitespace only, or punctuation only (`""`, `"   "`, `"!?"`) — raises `ValueError` with a message saying the title has no letters or digits. The Caller can catch it and choose a fallback (Assumed (headless)).

### Open questions
- New glossary terms: **Title** (domain term: the **Text** a Caller wants a slug for) and **Slug** (domain term: the URL-safe form of a Title, lowercase ASCII letters and digits joined by single hyphens).
  - Options: add both; add only Slug and call the input Text.
  - Assumed for now: add both.
- Letters outside ASCII: accented Latin letters (`é`), and letters with no ASCII form (`日本`, `Ωmega`).
  - Options: (a) fold accents to ASCII via Unicode decomposition and treat other characters as separators, raising `ValueError` when no ASCII letter or digit remains, so `"日本"` raises even though it has letters; (b) keep all Unicode letters and digits, lowercased, so the rule is exactly "no letters or digits"; (c) drop all non-ASCII without folding.
  - Assumed for now: (a), since URL slugs are conventionally ASCII; the error message and criterion then say "no ASCII letters or digits after folding accents".
- Apostrophes inside words (`"Don't stop"`).
  - Options: treat as separator (`"don-t-stop"`); drop them (`"dont-stop"`).
  - Assumed for now: separator, so every non-letter, non-digit character is handled the same way.
- A maximum slug length.
  - Options: none; an optional `max_length` parameter cutting at a hyphen.
  - Assumed for now: none; add it later as its own change if needed.
- Build questions for `/spec`: function name (assume `slugify(title: str) -> str`), exported from `textkit` and listed in `README.md`; non-`str` input is not checked (trust the type hints).
