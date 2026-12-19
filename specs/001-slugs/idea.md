## 2026-12-19 — Cap a Slug's length without cutting a word in half

### Problem
`slugify` returns a Slug as long as its Title. A Caller that stores Slugs in a field or URL with a length limit (here 50 characters) has to trim the Slug itself. A plain cut such as `slug[:50]` splits a group in half (`"...-introduc"`) or leaves a trailing hyphen. Every Caller ends up writing the same trimming code, which goes against the capability's goal that "Callers don't need their own slug code". *(Assumed (headless))*

### Why now
Long Titles, such as article headings, give Slugs well over 50 characters, which make unwieldy URLs and don't fit length-limited columns. Spec 001 deferred a cap (D4) "because no Caller needs one yet"; a Caller now needs one. *(Assumed (headless))*

### Who benefits
Callers that build URLs, file names or identifiers with a length limit, and the people who read those URLs. *(Assumed (headless))*

### Signals of success
- A Caller can ask for a Slug of at most 50 characters and never gets more.
- A capped Slug ends on a whole group, with no half group and no trailing hyphen.
- Callers no longer write their own trimming code.
- Callers that don't ask for a cap get exactly the Slugs they get today.

### Domain
- **Actors:** Caller.
- **Inputs:** a Title, as today, plus a maximum length the Caller asks for (e.g. 50).
- **Outputs:** a Slug of at most the maximum length, made of the leading whole groups of the uncapped Slug, joined by single hyphens.
- **Edge cases:** the Slug is already at or under the limit (unchanged) · exactly at the limit (unchanged) · the cut falls right after a group, so only its hyphen goes · the first group alone is longer than the limit · no cap asked for (behaviour as today) · two Titles that differ only after the cut give the same Slug (the Caller's problem, as clashes already are).
- **Error states:** the maximum length isn't a positive whole number → the Caller gets a `ValueError` · the Title has nothing usable → the existing `ValueError` (AC4), unchanged.

### Open questions
- Does every Slug get capped, or only when the Caller asks?
  - Options: always cap at 50 (changes current output for long Titles); cap only when the Caller asks.
  - Assumed for now (headless): only when the Caller asks, because the constitution's *Backwards compatible* principle forbids changing documented behaviour in a breaking way. This replaces non-goal "Capping the length of a Slug" and decision D4.
- Is 50 fixed, or chosen by the Caller?
  - Options: a fixed 50; a Caller-chosen maximum with no default; a Caller-chosen maximum with 50 suggested in the docs.
  - Assumed for now (headless): the Caller chooses the maximum; 50 is the motivating value and an example in the docs, not a hidden default.
- What counts as a "word" in a Slug?
  - Options: a hyphen-separated group of the Slug; a glossary Word (whitespace-split) of the Title.
  - Assumed for now (headless): a hyphen-separated group of the Slug. The Slug's glossary entry already says "groups", so no new term is needed. The glossary *Word* is about the Title and doesn't line up with groups (e.g. `"rock&roll"` is one Word but two groups).
- What happens when the first group alone is longer than the maximum?
  - Options: cut that group at the maximum; raise `ValueError`; return the whole first group, over the limit.
  - Assumed for now (headless): cut that group at the maximum. This is the only case where a group is cut; it keeps both "at most the maximum" and "never empty".
- What does the Caller see for an invalid maximum (0, negative, not an integer)?
  - Options: `ValueError`; treat it as "no cap"; Python's own error.
  - Assumed for now (headless): `ValueError` for 0 or less. For a non-integer, rely on Python's own error, matching D5.
- Build questions for `/spec`: parameter name and signature (e.g. `slugify(title, max_length=None)`), keyword-only or not, and the README update.
