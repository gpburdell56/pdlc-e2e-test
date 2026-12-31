# Capability 001: Slugs

Summary: Turns a Title into a Slug of at most 50 characters, for a Caller who needs a short, readable part of a URL. It covers which characters a Slug keeps, where a long one ends, and which Titles are refused.

**Components used:** none

## Goals
- **Outcome:** a **Caller** gets a short, readable, consistent **Slug** from any **Title** that has a letter or digit and doesn't begin with a **Word** too long for a **Slug**. **Without it:** each **Caller** writes their own rules, and what that costs them is not known. **Measured by:** not measured, because `textkit` collects no data about its use.

## Non-goals
- Making a **Slug** unique. Two **Titles** can give the same **Slug**, such as "C++" and "C#", or two long ones that begin with the same **Words**. A **Caller** who needs unique ones must check for that.
- Limiting the length of a **Slug** in percent-encoded form, in which one letter such as "é" takes several characters.
- Rewriting letters in another alphabet, such as "北京" as "beijing".

## User journey
1. The **Caller** passes one **Title** to `slugify`, such as "Hello, World!", and gets back its **Slug**, "hello-world". The **Slug** has the **Title**'s letters and digits in lower case, with a single hyphen in place of any other characters between them. → AC1, AC2, AC3

**Alternatives and failures**
- When the **Title** has an apostrophe, the **Caller** gets a **Slug** that isn't split there. → AC4
- When the **Title** is too long for a **Slug** of 50 characters, the **Caller** gets a **Slug** of its first **Words**, each one whole. → AC6
- When the **Title** has no letters or digits, the **Caller** gets a `ValueError` and no **Slug**. → AC5
- When the first **Word** alone is too long for a **Slug**, the **Caller** gets a `ValueError` and no **Slug**. → AC7

## Requirements & acceptance criteria

### AC1 — Letters and digits are kept in lower case
- **Given** a **Title** with letters or digits of any script
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** has those letters and digits in the same order, up to where AC6 ends it, with the letters in lower case and their accents and vowel signs kept

### AC2 — Everything else becomes single hyphens
- **Given** a **Title** with other characters, such as spaces, punctuation, symbols or hyphens
- **When** the **Caller** calls `slugify` with it
- **Then** each run of them between two letters or digits that the **Slug** keeps becomes one hyphen, and the **Slug** neither starts nor ends with a hyphen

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
- **Then** it raises a `ValueError` whose message starts with "No Slug for this Title:" and then says that the **Title** has no letters or digits

### AC6 — A Slug has at most 50 characters and never part of a Word
- **Given** a **Title** that would give a **Slug** of more than 50 characters, hyphens included, and that AC7 doesn't refuse
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** is made from the **Title**'s first **Words**, as many as fit in 50 characters, and ends before the first **Word** that doesn't fit

### AC7 — A Title whose first Word is too long is refused
- **Given** a **Title** whose first **Word** with a letter or digit would by itself give a **Slug** of more than 50 characters
- **When** the **Caller** calls `slugify` with it
- **Then** it raises a `ValueError` whose message says that the first **Word** is too long and that the limit is 50 characters

## Decisions
- **D1 — Letters and digits of every script count, and stay as they are.** Chosen over keeping only a–z and 0–9, because "北京" has letters and so must not raise, and over rewriting them as a–z, because the Python standard library can't do that for every script. Browsers and servers may show or send such letters in percent-encoded form. **Assumed (headless)**
- **D2 — Accents are kept, so "Café" gives "café".** Chosen over removing them, because in some languages the accent makes a different letter. **Assumed (headless)**
- **D3 — A letter or digit is what Python's `str.isalpha` or `str.isdigit` accepts.** So "²" is a digit, but "½" and "™" are neither. Chosen over `str.isalnum`, which also accepts fractions, and over a list of our own, which would need upkeep. **Assumed (headless)**
- **D4 — The separator is a hyphen.** Chosen over an underscore, because hyphens are the usual choice in URLs and stay visible in underlined links. **Assumed (headless)**
- **D5 — Apostrophes are left out.** Chosen over treating them like other punctuation, because "dont-stop" reads better than "don-t-stop". **Assumed (headless)**
- **D6 — The function is called `slugify`.** Chosen over `slug` and `title_to_slug`, because other libraries use this name for the same job. **Assumed (headless)**
- **D7 — Every Unicode combining mark that follows a letter belongs to that letter and is kept.** Accents and vowel signs are such marks. A mark anywhere else, such as in a keycap emoji, counts as one of the other characters. Chosen over a list of the marks to keep, which would need upkeep for every script. The cost is that a rare invisible mark after a letter, such as one that asks for emoji style, stays in the **Slug**. **Assumed (headless)**
- **D8 — The limit is always 50, and a Caller can't change it.** Chosen over an optional limit, because one fixed limit is what was asked for and it keeps every **Slug** consistent. **Assumed (headless)**
- **D9 — A long Slug ends only between two Words of the Title.** Chosen over ending it at any hyphen, because "3.14" and "mother-in-law" are each one **Word**, and "3" or "mother-in" would be half of it. The cost is that some **Slugs** are shorter than they could be. **Assumed (headless)**
- **D10 — A first Word that is too long is refused.** Chosen over cutting that **Word** and over going past 50 characters, because each breaks half of the rule. The cost is that a long **Title** in a script written without spaces, such as Chinese, can be refused; the **Caller** can then give a shorter one or add spaces. **Assumed (headless)**
- **D11 — The limit counts Unicode characters, as Python's `len` does.** Chosen over counting bytes or the percent-encoded form, because a **Caller** can check it easily and it treats every script the same. A vowel sign or accent stored as its own character counts as one. **Assumed (headless)**
- **D12 — A Slug ends at the first Word that doesn't fit, even if a later one would.** Chosen over filling the space with a later, shorter **Word**, because leaving out one in the middle can change the meaning. **Assumed (headless)**
- **D13 — Only the message in AC5 has to start with "No Slug for this Title:".** Chosen over giving the message in AC7 the same start, because the fixed start was asked for only when a **Title** has no letters or digits. The cost is that a **Caller** can't recognise both refusals by one start. **Assumed (headless)**
