## 2026-12-19 — Turn a title into a URL slug

### Problem
A Caller that publishes pages, posts or records under readable URLs has to turn a human title ("Hello, World!") into a URL-safe slug ("hello-world"). `textkit` has nothing for this today, so each Caller writes its own ad-hoc code. That code gives inconsistent results for punctuation, repeated spaces and accents, and it quietly produces an empty slug when the title has nothing usable in it. *(Assumed (headless))*

### Why now
`textkit` is a small text-utility library, and a slug helper is a common, self-contained utility that fits it well. Making it fail loudly on unusable titles prevents broken URLs further down. *(Assumed (headless))*

### Who benefits
Callers (developers whose code imports `textkit`) who build URLs, file names or identifiers from titles.

### Signals of success
- A Caller gets the same slug for the same Text every time, with no setup.
- No title ever produces an empty or hyphen-only slug: such titles raise `ValueError` instead.
- Callers stop needing their own slug code (the README documents the function).

### Domain
- **Actors:** Caller.
- **Inputs:** a title, a Text supplied by the Caller (typically typed by an end user or taken from content metadata).
- **Outputs:** a slug: a non-empty `str` of lowercase ASCII letters and digits, with single hyphens between groups and no hyphen at the start or end, e.g. `"Hello, World!"` → `"hello-world"`. *(Assumed (headless))*
- **Edge cases:** leading or trailing whitespace and punctuation (stripped); runs of spaces, punctuation, underscores or hyphens (collapse to one hyphen); upper case (lowered); digits only (`"2024"` → `"2024"`); a title that is already a slug (returned unchanged); accented letters (`"Café"` → `"cafe"`, see Open questions); very long titles (no cap, see Open questions); two different titles that give the same slug (allowed; uniqueness is the Caller's job, because functions keep no state).
- **Error states:** an empty title, or one with no letters or digits (`""`, `"   "`, `"!!!"`, `"—"`), raises `ValueError` with a message saying the title has no letters or digits to make a slug from. The Caller can catch it and ask the end user for another title.

### Open questions
- How are non-ASCII letters handled?
  - Options: (a) fold accents to ASCII via Unicode decomposition and drop what has no ASCII form; (b) keep Unicode letters in the slug; (c) drop all non-ASCII characters without folding.
  - Assumed for now: (a): `"Café Déjà Vu"` → `"cafe-deja-vu"`.
- A title whose only letters have no ASCII form (e.g. `"日本語"`): `ValueError` or something else?
  - Options: (a) `ValueError`, because the slug would be empty; (b) keep Unicode (only if (b) above is chosen).
  - Assumed for now: (a). The rule becomes "raises `ValueError` when the slug would be empty", which covers "no letters or digits".
- Apostrophes inside words: `"Don't Panic"` → `"dont-panic"` or `"don-t-panic"`?
  - Options: (a) drop apostrophes; (b) treat them like any other separator.
  - Assumed for now: (a) `"dont-panic"`, because it reads better.
- A maximum slug length?
  - Options: (a) none; (b) an optional `max_length` parameter that cuts at a hyphen boundary.
  - Assumed for now: (a) none; a cap can be added later as a separate change.
- Non-`str` input (e.g. `None`)?
  - Options: (a) no special handling (whatever Python raises); (b) an explicit `TypeError`.
  - Assumed for now: (a), like `word_count`.
- Glossary: add **Title** (domain term: a Text a Caller wants to turn into a Slug) and **Slug** (domain term: the URL-safe identifier made from a Title). For /spec to propose.
- Build questions for /spec: the function's name and signature (e.g. `slugify(title: str) -> str`), where it lives in `textkit`, and the README entry.
