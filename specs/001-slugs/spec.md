# Capability 001: Slugs

Summary: Turns a Title into a Slug, for a Caller who needs a readable part of a URL. It covers which characters a Slug keeps and what happens when a Title has nothing to keep.

**Components used:** none

## Goals
- **Outcome:** a **Caller** gets a readable, consistent **Slug** from any **Title** that has a letter or digit. **Without it:** each **Caller** writes their own rules, and what that costs them is not known. **Measured by:** not measured, because `textkit` collects no data about its use.

## Non-goals
- Making a **Slug** unique. Two **Titles** can give the same **Slug**, such as "C++" and "C#", so a **Caller** who needs unique ones must check for that.
- Limiting the length of a **Slug**. It grows with its **Title**.
- Rewriting letters in another alphabet, such as "北京" as "beijing".

## User journey
1. The **Caller** gives a **Title** to `slugify` and gets back its **Slug**: the letters and digits in lower case, with hyphens between the parts. → AC1, AC2, AC3

**Alternatives and failures**
- When the **Title** has an apostrophe, the **Caller** gets a **Slug** that isn't split there. → AC4
- When the **Title** has no letters or digits, the **Caller** gets a `ValueError` and no **Slug**. → AC5

## Requirements & acceptance criteria

### AC1 — Letters and digits are kept in lower case
- **Given** a **Title** with letters or digits of any script
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** has those letters and digits in the same order, with the letters in lower case and their accents and vowel signs kept

### AC2 — Everything else becomes single hyphens
- **Given** a **Title** with other characters, such as spaces, punctuation, symbols or hyphens
- **When** the **Caller** calls `slugify` with it
- **Then** each run of them between two letters or digits becomes one hyphen, and the **Slug** neither starts nor ends with a hyphen

### AC3 — How an accented letter is stored makes no difference
- **Given** two **Titles** that differ only in how Unicode stores an accented letter: as one character, or as a letter and a separate accent
- **When** the **Caller** calls `slugify` with each
- **Then** both give the same **Slug**, with the accented letter as one character where Unicode has one

### AC4 — Apostrophes are left out
- **Given** a **Title** with a straight (`'`) or curly (`’`) apostrophe
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** is the same as if the apostrophe weren't there, so "Don't" gives "dont"

### AC5 — A Title with no letters or digits is refused
- **Given** a **Title** with no letters or digits, an empty one included
- **When** the **Caller** calls `slugify` with it
- **Then** it raises a `ValueError` whose message says that the **Title** has no letters or digits

## Decisions
- **D1 — Letters and digits of every script count, and stay as they are.** Chosen over keeping only a–z and 0–9, because "北京" has letters and so must not raise, and over rewriting them as a–z, because the Python standard library can't do that for every script. Browsers and servers may show or send such letters in percent-encoded form. **Assumed (headless)**
- **D2 — Accents are kept, so "Café" gives "café".** Chosen over removing them, because in some languages the accent makes a different letter. **Assumed (headless)**
- **D3 — A letter or digit is what Python's `str.isalpha` or `str.isdigit` accepts.** So "²" is a digit, but "½" and "™" are neither. Chosen over `str.isalnum`, which also accepts fractions, and over a list of our own, which would need upkeep. **Assumed (headless)**
- **D4 — The separator is a hyphen.** Chosen over an underscore, because hyphens are the usual choice in URLs and stay visible in underlined links. **Assumed (headless)**
- **D5 — Apostrophes are left out.** Chosen over treating them like other punctuation, because "dont-stop" reads better than "don-t-stop". **Assumed (headless)**
- **D6 — The function is called `slugify`.** Chosen over `slug` and `title_to_slug`, because other libraries use this name for the same job. **Assumed (headless)**
- **D7 — Every Unicode combining mark that follows a letter belongs to that letter and is kept.** Accents and vowel signs are such marks. A mark anywhere else, such as in a keycap emoji, counts as one of the other characters. Chosen over a list of the marks to keep, which would need upkeep for every script. The cost is that a rare invisible mark after a letter, such as one that asks for emoji style, stays in the **Slug**. **Assumed (headless)**
