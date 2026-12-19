# 001-add-slugify: Turn a title into a URL slug

<!-- The start of this change's plan, on branch spec/001-add-slugify. /spec turns this file into the
     plan once the idea is in the spec; /build deletes it when the work is built. -->

**Capability:** `specs/001-slugs/spec.md` (new)
**Idea captured:** 2026-12-19

## Idea

### Problem
A Caller who builds URLs from human-written titles (blog posts, pages, headings) has to write their own code to turn a title into a URL slug, and those hand-rolled versions disagree on case, separators and punctuation. A title with nothing usable in it, such as `"!!!"` or `""`, can quietly produce an empty slug and a broken URL.

### Why now
textkit only has `word_count` so far. A slug function is the next common text task Callers need, and its failure case for unusable titles should be fixed now, before Callers start relying on another behaviour.

### Who benefits
- Callers that make URLs, file names or anchors from titles.

### Signals of success
- Callers get the same slug for the same title every time, with no code of their own.
- A title with no letters or digits always fails loudly with `ValueError`. It never produces an empty slug.

### Domain
- **Actors:** Caller.
- **Inputs:** a title (a Text), given by the Caller as a `str`.
- **Outputs:** a slug, a `str` containing only lowercase letters, digits and single hyphens between them, with no leading or trailing hyphen.
- **Edge cases:** mixed case (`"Hello World"` → `"hello-world"`); runs of spaces or punctuation (`"a -- b!!"` → `"a-b"`); leading or trailing punctuation or whitespace; titles that are already slugs (unchanged); digits only (`"2024"` → `"2024"`); non-ASCII letters (`"Café"`); very long titles (no cap).
- **Error states:** a title with no letters or digits (`""`, `"   "`, `"!!!"`) raises `ValueError` with a message saying the title has no letters or digits. The Caller can catch it and fall back to something else, such as an id.

### Open questions
- **Non-ASCII letters:** what happens to `"Café"` or `"日本"`?
  - Options: (a) keep Unicode letters and digits, lowercased (`"café"`, `"日本"`); (b) transliterate to ASCII with NFKD and drop the rest (`"cafe"`, but `"日本"` becomes empty, which conflicts with the error rule); (c) drop all non-ASCII characters.
  - Assumed (headless): (a). It is the only option where "has letters or digits" is the same as "produces a non-empty slug".
- **Apostrophes and similar punctuation inside words:** does `"Don't Panic"` become `"don-t-panic"` or `"dont-panic"`?
  - Options: (a) treat them as separators like all other punctuation; (b) delete apostrophes without a separator.
  - Assumed (headless): (a), which keeps the rule simple.
- **Length cap:**
  - Options: none; a fixed maximum; an optional parameter.
  - Assumed (headless): none. Callers can trim the slug themselves.
- **Duplicate titles / unique slugs:**
  - Options: out of scope; add a suffix.
  - Assumed (headless): out of scope. Public functions are pure and keep no shared state (constitution).
- **New glossary terms** for `/spec` to propose: **Title** (domain term: the Text a Caller wants to turn into a Slug) and **Slug** (domain term: a lowercase, hyphen-separated form of a Title, made of letters and digits, for use in URLs).
  - Assumed (headless): add both, as worded here.
- **Build questions for `/spec`:** the function name (assumed `slugify(title: str) -> str`, exported from `textkit`), and whether to use `str.isalnum` or a regex to classify characters.
