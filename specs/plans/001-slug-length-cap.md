# 001-slug-length-cap: Cap a Slug at 50 characters on a word boundary

<!-- The start of this change's plan, on branch spec/001-slug-length-cap. /spec turns this file into the
     plan once the idea is in the spec; /build deletes it when the work is built. -->

**Capability:** `specs/001-slugs/spec.md`
**Idea captured:** 2026-12-19

Size: full — reverses decision D4 and the "maximum Slug length" non-goal, and adds an acceptance criterion.

## Idea

### Problem
`slugify` returns a **Slug** as long as the **Title** it came from. A **Caller** that puts a **Slug** in a URL path, a file name or a fixed-size database column gets very long or oversized values from long **Titles**. The **Caller** then has to cut it themselves, often in the middle of a word (`"how-to-configure-the-netw"`), which reads badly and differs from one **Caller** to the next.

### Why now
Long **Titles**, such as full article headings, are a normal input for `slugify`. D4 leaves out a length limit only because no **Caller** needed one; this request is that need.

### Who benefits
Every **Caller** of `slugify`, and the people who read the URLs and file names built from its **Slugs**.

### Signals of success
- No **Slug** from `slugify` is longer than 50 characters.
- A cut **Slug** ends with a whole word and no hyphen, e.g. `"how-to-configure-the-network"` rather than `"how-to-configure-the-netw"`.
- A full **Slug** of 50 characters or fewer comes back whole, as AC1 to AC3 give it.
- The same **Title** still always gives the same **Slug**.

### Domain
- **Actors:** **Caller**.
- **Inputs:** a **Title** of any length, passed to `slugify`; no new parameter (Assumed (headless): the cap is always on, fixed at 50).
- **Outputs:** a **Slug** of at most 50 characters. If the full **Slug** is longer, the result is its longest prefix that ends at the end of a word (a run of letters and digits between hyphens) and fits in 50 characters, with no hyphen at the end.
- **Edge cases:** a **Slug** of exactly 50 characters (unchanged); a cut that would land right on a hyphen (drop the hyphen); a first word longer than 50 characters (see Open questions); a very long **Title** of thousands of characters; a **Title** whose accents fold (AC2) before the length is measured.
- **Error states:** none new. A **Title** with nothing to keep still raises `ValueError` (AC3). Truncation never produces an empty **Slug**.

### Open questions
- **The first word of the Slug alone is longer than 50 characters** (e.g. a 60-letter word or a long run of digits).
  - Options: cut that word hard at 50 characters; keep the whole word and exceed 50; raise `ValueError`.
  - Assumed (headless): cut it hard at 50 characters. Callers rely on the length limit (column sizes, file names), so it outranks the rule against cutting a word.
- **Name for "a word in a Slug".** The glossary's **Word** splits **Text** on whitespace, but in a **Slug** the parts are split by hyphens.
  - Options: add a glossary term such as **Slug word** (a run of ASCII letters and digits in a **Slug**, between hyphens or its ends); widen **Word**; describe it inline in the criterion.
  - Assumed (headless): add the glossary term **Slug word** in /spec.
- **Is the cap fixed or configurable?**
  - Options: fixed at 50 with no parameter; an optional `max_length: int = 50` parameter.
  - Assumed (headless): fixed at 50, no parameter. That is what the request asks for and it keeps one predictable rule. A parameter can come as its own change.
- **How length is measured.**
  - Options: characters of the **Slug**; bytes.
  - Assumed (headless): characters. A **Slug** is ASCII, so the two are the same.
- **Spec bookkeeping for /spec:** drop the "A maximum **Slug** length" non-goal and replace D4 with the new decision; update the Summary.
