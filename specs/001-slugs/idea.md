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

## 2026-12-18 — Cap slug length at 50 characters on a word boundary

### Problem
`slugify` never shortens a *Slug* (AC1, D3), so a long *Title* gives a *Slug* that is just as long. A *Library user* who puts the *Slug* in a URL, a file name or a database column with a length limit gets unwieldy URLs, or has to cut the *Slug* themselves. A naive cut such as `slug[:50]` splits a word in half (`...-introduction-to-pyth`) or leaves a trailing hyphen. Each *Library user* then writes their own trimming code, and those versions disagree.

### Why now
`slugify` has just shipped (001-slugs AC1–AC5). Its first callers are about to depend on it, and URLs are hard to change once published. Settling the length rule now means it holds for every *Slug* from the start.

### Who benefits
- *Library user*: gets *Slugs* that fit common length limits without writing trimming code.
- People who read or share the resulting URLs: shorter paths that still end on a whole word.

### Signals of success
- No *Slug* from `slugify` is longer than 50 characters unless the *Library user* asks for a different limit.
- A shortened *Slug* ends on a whole run of letters and digits: never a partial run and never a trailing hyphen.
- A *Slug* already within the limit comes back exactly as it does today.

### Domain
- **Actors:** *Library user* (calls `slugify` from Python code).
- **Inputs:** a *Title*, as today. Optionally a maximum length, given by the *Library user* when 50 doesn't fit their use.
- **Outputs:** a *Slug* of at most the maximum length (50 by default). If the full *Slug* is longer, the result keeps as many whole runs from the start as fit, joined by single hyphens.
- **Edge cases:** a *Slug* of exactly 50 characters stays as it is; a *Slug* of 51 drops its last run(s); a cut that would fall right after a hyphen keeps only the runs before it, with no trailing hyphen; the first run alone is longer than the limit (e.g. a 60-letter word or a long run of digits); a very long *Title* (thousands of characters); two different long *Titles* that shorten to the same *Slug*.
- **Error states:** a maximum length that is not a positive whole number (`0`, `-5`) gives a `ValueError`; one that isn't an `int` (`"50"`, `5.0`) gives a `TypeError`. A *Title* with nothing usable still raises `ValueError` as in AC4, whatever the limit.

### Open questions
- **Always cap, or only when asked?**
  - Options: (a) always cap at a fixed 50; (b) cap at 50 by default, and the *Library user* can pass a different maximum length; (c) no cap by default, and the *Library user* opts in.
  - Assumed for now: (b). The request says slugs *must* be at most 50, so the default protects every caller, while a different limit is still possible. *(Assumed (headless))*
- **Opting out of the cap:** can the *Library user* ask for no cap at all (e.g. to keep today's behaviour)?
  - Options: (a) yes, by passing "no limit" (e.g. `None`); (b) no, but any positive limit is allowed, however large.
  - Assumed for now: (a). It gives callers who relied on full-length *Slugs* a one-line way back. *(Assumed (headless))*
- **What "a word" means in a *Slug*:** the glossary's *Word* is a run of non-whitespace in a *Text*, but a *Slug* is made of runs of ASCII letters and digits (AC1); `"Don't"` gives the two runs `don` and `t`.
  - Options: (a) cut only between runs, at a hyphen in the *Slug*; (b) cut only where the *Title* had whitespace, so a *Title* *Word* is never split.
  - Assumed for now: (a). It depends only on the *Slug* and is simple to state. `/spec` may propose a glossary term for a run (e.g. *Slug part*) so the spec doesn't overload *Word*. *(Assumed (headless))*
- **First run longer than the limit:** there is no hyphen to cut at.
  - Options: (a) cut that run at the limit, the one case where a word is split; (b) return the whole first run, over the limit; (c) raise `ValueError`.
  - Assumed for now: (a). "At most 50" stays a guarantee, and a single 50+ character run is rare; the result is still a valid, non-empty *Slug*. *(Assumed (headless))*
- **Clashes from shortening:** two *Titles* that differ only after the first 50 characters give the same *Slug*.
  - Assumed for now: accepted. As D6 says, `slugify` is pure and making *Slugs* unique is the *Library user*'s job. *(Assumed (headless))*
- **Existing callers:** AC1 promises "never shortened". Long *Titles* will now give shorter *Slugs*.
  - Assumed for now: accepted as an intended change. AC1, D3 and the non-goal are updated in `/spec`, and the README says so. *(Assumed (headless))*
- **Build questions for `/spec`:** argument name and signature (e.g. `slugify(title: str, max_length: int | None = 50) -> str`), whether `bool` counts as an `int` for the limit, the exact error messages, and the README update.
