# 001-cap-slug-length: Cap a Slug at 50 characters without cutting a word

**Capability:** `specs/001-slugs/spec.md`
**Idea captured:** 2026-12-19

## Idea

### Problem
`slugify` keeps every letter and digit of a Title (AC3, D3), so a long Title gives a Slug too long for a tidy URL, file name or anchor. Each Caller then trims the Slug in its own way. A plain `slug[:50]` cuts a word in half (`"…-introduc"`) or leaves a trailing hyphen, and different Callers trim differently, so one Title ends up with different Slugs.

### Why now
Assumed (headless): Callers put Slugs in URLs, where long Titles give unwieldy links, and the user asked for one length rule in textkit before each Caller writes its own trimming code.

### Who benefits
Callers that use Slugs in URLs, file names or anchors, and the people who read those links.

### Signals of success
- No Slug from `slugify` is longer than 50 characters.
- A Slug that was shortened ends at the end of a word, never mid-word and never with a hyphen, except when its first word alone is longer than 50 characters.
- Callers stop trimming Slugs themselves.
- A Slug that already fits is unchanged.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title, as today; no new argument.
- **Outputs:** a Slug of at most 50 characters. If the full Slug is longer, it is cut back to the longest run of whole words, with their hyphens, that fits in 50.
- **Edge cases:** a full Slug of exactly 50 characters (unchanged); 51 characters (cut at the last hyphen at or before 50); a first word alone longer than 50 (cut hard at 50, see Open questions); letters outside ASCII (counted as one character each, after NFC); a cut that lands just after a hyphen (no trailing hyphen is left).
- **Error states:** none new. A Title with no letters or digits still raises `ValueError` (AC4). Shortening never makes a Slug empty.

### Open questions
- Always shorten, or only when the Caller asks?
  - Options: always shorten to 50; an optional `max_length` parameter with default 50; an optional parameter with no limit by default.
  - Assumed (headless): always shorten to a fixed 50, with no parameter. The idea says "must", and no Caller needs another limit yet. This reverses D3 and the non-goal "Limiting the length of a Slug", and replaces AC3.
- What counts as a "word" when shortening?
  - Options: a run of letters and digits in the Slug, the parts between hyphens; a glossary Word of the Title, which is whitespace-separated.
  - Assumed (headless): a run of letters and digits in the Slug. After `slugify`, every separator is a hyphen (D2), so `"don-t"` counts as two runs. `/spec` should propose a glossary term for it, or use "run" consistently and define it.
- The first word alone is longer than 50 characters.
  - Options: cut it hard at 50; keep it whole and go over 50; raise `ValueError`.
  - Assumed (headless): cut it hard at 50. "At most 50" is the guarantee that always holds; "whole words" gives way only when the limit can't otherwise be met.
- How is length measured?
  - Options: characters (code points) of the Slug; UTF-8 bytes; length after percent-encoding.
  - Assumed (headless): characters (code points) of the Slug, after NFC normalisation, i.e. `len(slug)`.
- Shortening makes two long Titles that share a prefix give the same Slug.
  - Options: accept it; add a suffix such as a hash.
  - Assumed (headless): accept it. Uniqueness stays a non-goal, since textkit functions keep no shared state.
