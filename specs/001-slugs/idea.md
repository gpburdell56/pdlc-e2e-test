## 2026-12-18 — Turn a title into a URL slug

### Problem
A *Library user* who publishes content (blog posts, docs pages, records) often needs a URL-safe identifier made from a human-written title, such as `"Hello, World!"` → `hello-world`. Today textkit has no way to do this. Each *Library user* writes their own ad-hoc regex, and those versions disagree on case, punctuation, repeated separators and empty results. A title with nothing usable in it, such as `"!!!"` or `""`, quietly becomes an empty slug and then a broken or colliding URL.

### Why now
textkit is starting to grow beyond `word_count`. Slugs are the most common text utility after counting, and it is cheap to settle the rules now, before callers depend on some other behaviour.

### Who benefits
- *Library user*: gets one predictable, tested function in place of a hand-rolled regex.
- People who read the resulting URLs: they get short, readable, consistent paths.

### Signals of success
- The same title always gives the same slug (deterministic, pure).
- Every slug that comes out uses only lowercase ASCII letters, digits and single hyphens, never starts or ends with a hyphen, and is never empty.
- A title with no letters or digits fails loudly with `ValueError` and never yields an empty slug.

### Domain
- **Actors:** *Library user* (calls the function from Python code).
- **Inputs:** a *Title*, a *Text* written for people, taken from the *Library user*'s own data (e.g. a post heading).
- **Outputs:** a *Slug*, a string of lowercase ASCII letters and digits in runs joined by single hyphens, e.g. `"Hello, World!"` → `"hello-world"`.
- **Edge cases:** leading or trailing spaces and punctuation (`"  --Hi--  "` → `"hi"`); runs of mixed separators (`"a  -_/ b"` → `"a-b"`); already-slug input stays as it is (`"hello-world"` → `"hello-world"`); digits only (`"2026"` → `"2026"`); mixed case (`"HeLLo"` → `"hello"`); accented letters (`"Café"` → `"cafe"`); very long titles.
- **Error states:** a *Title* with no letters or digits (`""`, `"   "`, `"!!!"`) raises `ValueError` with a message saying the title has no letters or digits. The *Library user* catches it and picks a fallback (e.g. an id).

### Open questions
- **Proposed glossary entries:** *Title* (domain term): "A *Text* written for people, from which a *Slug* is made." *Slug* (domain term): "A URL-safe identifier made from a *Title*: lowercase ASCII letters and digits, in runs joined by single hyphens." Not yet added; to confirm in `/spec`.
  - Assumed for now: add both as worded. *(Assumed (headless))*
- **Non-ASCII letters:** how are accented letters (`é`) and letters with no ASCII form (`日本`, `Ж`) handled?
  - Options: (a) fold accents to ASCII and treat letters with no ASCII form as separators; (b) keep Unicode letters in the slug, lowercased; (c) transliterate every script (needs a dependency, which breaks the stdlib-only principle).
  - Assumed for now: (a). Then a *Title* such as `"日本"` has letters but none that survive, and it also raises `ValueError`. The error rule then reads "no letters or digits that can appear in a *Slug*". *(Assumed (headless))*
- **Apostrophes and other in-word punctuation:** `"Don't stop"` → `"dont-stop"` or `"don-t-stop"`?
  - Options: (a) drop apostrophes, so the word stays whole; (b) treat every non-alphanumeric character as a separator.
  - Assumed for now: (b). It is simpler and predictable, with one rule for all punctuation. *(Assumed (headless))*
- **Length cap:** should slugs be cut to a maximum length?
  - Options: (a) no cap; (b) an optional `max_length` argument that cuts at a hyphen boundary.
  - Assumed for now: (a), no cap. A cap can come later as its own change. *(Assumed (headless))*
- **Non-string input** (`None`, `123`): what does the *Library user* see?
  - Options: (a) `TypeError`; (b) undefined, with type hints only.
  - Assumed for now: (a), `TypeError`, consistent with Python built-ins. *(Assumed (headless))*
- **Uniqueness:** should the function avoid clashes with existing slugs (`hello-world-2`)?
  - Assumed for now: no. The function is pure (constitution), so de-duplication is the *Library user*'s job. *(Assumed (headless))*
- **Build questions for `/spec`:** function name and signature (e.g. `slugify(title: str) -> str`), whether it goes in `textkit/__init__.py` or its own module, and the README update the definition of done requires.
