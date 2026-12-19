## 2026-12-18 — Cap Slug length at 50 characters on a word boundary

<!-- Assumed (headless): nobody could answer the domain interview; every answer below is the recommended one. Review in the pull request. -->

### Problem
`slugify` returns a Slug as long as its Title, so a long Title gives a long Slug. Long Slugs make URLs hard to read and share, and can overflow the fixed-width columns and path limits where Callers store them. Today each Caller has to cut the Slug itself, and a naive cut (`slug[:50]`) splits a word in half (`"…-introduct"`) or leaves a trailing hyphen, which is no longer a valid Slug. This reverses decision D4 and the non-goal "A maximum Slug length" in the current spec.

### Why now
Assumed (headless): Callers are building URLs from real, often long, Titles now, and every one of them would otherwise write the same fiddly truncation code.

### Who benefits
Callers that put Slugs in URLs or store them, and the people who read those URLs.

### Signals of success
- No Slug from `slugify` is longer than 50 characters.
- A truncated Slug still ends on a whole word and is still a valid Slug (no trailing hyphen).
- Callers no longer cut Slugs themselves.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title, as today.
- **Outputs:** a Slug of at most 50 characters. If the full Slug is longer, the Slug keeps as many leading hyphen-separated parts as fit within 50 characters and drops the rest.
- **Edge cases:** full Slug of exactly 50 characters (returned unchanged); 51 characters where the cut falls right after a whole part (drop only the trailing hyphen and the rest); a single part longer than 50 characters (e.g. a 60-letter word or a long run of digits); a first part that fits but the second doesn't (Slug is just the first part); accented Titles, where length counts the Slug's ASCII characters, not the Title's.
- **Error states:** none new. A Title that can't make a Slug still raises ValueError, and a non-`str` still raises TypeError, as today.

### Open questions
- What is a "word" for truncation? The glossary's Word is a run of non-whitespace in a Text, but `"Don't"` becomes two Slug parts (`don-t`).
  - Options: a hyphen-separated part of the Slug; a Word of the Title.
  - Assumed for now: a hyphen-separated part of the Slug, since that is what the Caller sees and it keeps the rule simple. `/spec` should propose a glossary term for it (e.g. **Slug part** — domain term — "a run of letters and digits in a Slug, between hyphens or at its ends").
- What happens when the first part alone is longer than 50 characters?
  - Options: cut that part at 50 characters (the only case where a word is cut); return the whole part, over 50; raise ValueError.
  - Assumed for now: cut it at 50 characters. The length cap is the promise that protects URLs and storage, so it wins over keeping the word whole; raising would reject valid Titles.
- Is the cap always on, or can the Caller change or turn it off?
  - Options: always 50; 50 by default, Caller can pass another limit or none; off by default, Caller opts in.
  - Assumed for now: 50 by default, and the Caller can pass another positive limit. Exact interface (parameter name, whether `None` means no cap, what an invalid limit raises) is a build question for `/spec`.
- Does this break existing Callers?
  - Options: accept the change in behaviour for Titles whose Slug is over 50 characters; keep the old behaviour by default.
  - Assumed for now: accept it. textkit has no released version yet, and the idea says Slugs *must* be capped.
