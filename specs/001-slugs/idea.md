## 2026-12-18 — Turn a title into a URL slug

<!-- Assumed (headless): nobody could answer the interview; every answer below is the recommended one. Review in /spec. -->

### Problem
A Caller that builds URLs from human-written titles (blog posts, pages, documents) has to write its own code to turn a title into a slug. Each Caller does it a bit differently: some keep capitals, some leave double hyphens or a hyphen at the end, and some quietly return an empty string for a title like `"!!!"`. That empty string then becomes a broken URL. textkit has no function for this today.

### Why now
textkit's only function is a word count. A slug function is the next most common text task Callers ask for, and it is small enough to grow the PDLC on.

### Who benefits
- Callers (and the developers who write them) who need URL-safe identifiers from titles.

### Signals of success
- A Caller gets the same slug for the same title every time, with no code of its own.
- A title that can't make a slug fails loudly with ValueError instead of producing an empty or broken URL.
- The function appears in `README.md` and can be imported from `textkit`.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title (`str`) from the Caller, usually human-written. It may hold punctuation, extra whitespace, mixed case or accented letters.
- **Outputs:** a Slug (`str`): lowercase ASCII letters and digits in runs joined by single hyphens, with no hyphen at the start or end. For example, `"  Hello, World!  "` → `"hello-world"`.
- **Edge cases:** Title that is already a slug (unchanged); leading, trailing or repeated whitespace or punctuation (collapsed); digits only (`"2024"` → `"2024"`); accented letters (`"Café"` → `"cafe"`); a very long Title (no cap, see below).
- **Error states:** a Title with no letters or digits (`""`, `"   "`, `"!!!"`) raises ValueError, and the message says the Title has no letters or digits. There is no partial result.

### Open questions
- Glossary: add **Title** and **Slug**?
  - Options: add both; add only Slug; use plain "text" instead.
  - Assumed for now: add both. **Title** (domain term): a human-readable `str` a Caller wants to turn into a Slug. **Slug** (domain term): a non-empty `str` of lowercase ASCII letters and digits in runs joined by single hyphens, with no leading or trailing hyphen.
- How are non-ASCII letters handled?
  - Options: remove accents to ASCII and drop letters with no ASCII form; keep Unicode letters in the Slug; drop every non-ASCII character.
  - Assumed for now: remove accents (`"Crème Brûlée"` → `"creme-brulee"`) and drop letters with no ASCII form.
- Which rule raises ValueError: "no letters or digits", or "the Slug would be empty"? These differ for a Title like `"日本語"`, which has letters but no ASCII form.
  - Options: raise whenever the Slug would be empty (a superset of the stated rule); raise only for no letters or digits and return something else for `"日本語"`.
  - Assumed for now: raise ValueError whenever the Slug would be empty. That covers every Title with no letters or digits.
- How are apostrophes and other in-word punctuation handled (`"Don't Panic"`)?
  - Options: treat them as separators (`"don-t-panic"`); remove apostrophes (`"dont-panic"`).
  - Assumed for now: every character that isn't an ASCII letter or digit is a separator (`"don-t-panic"`). The rule stays simple.
- Is there a maximum Slug length?
  - Options: no cap; an optional `max_length` parameter that cuts at a hyphen boundary.
  - Assumed for now: no cap. A Caller can trim the Slug itself, and a cap can come later as its own change.
- What happens when the input isn't a `str` (`None`, `bytes`)?
  - Options: raise TypeError; follow Python's default behaviour.
  - Assumed for now: raise TypeError.
- Uniqueness of Slugs (two Titles giving the same Slug) is out of scope. The function does no I/O, so the Caller handles collisions.
- Build questions for /spec: the function name (e.g. `slugify`), how accents are removed (`unicodedata` normalization, standard library only), and the test layout.
