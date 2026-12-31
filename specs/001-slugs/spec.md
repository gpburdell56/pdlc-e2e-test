# Capability 001: Slugs

Summary: Turns a Title into a Slug of at most 50 characters, for a Caller who needs a short, readable part of a URL. It covers the lower case, the hyphens between the parts, and which Titles are refused; the Text Cleaner settles which characters a Slug keeps and where a long one ends.

**Components used:** [Text Cleaner](../components/text-cleaner.md)

## Goals
- **Outcome:** a **Caller** gets a short, readable, consistent **Slug** from any **Title** that has a letter or digit and doesn't begin with a **Word** too long for a **Slug**. **Without it:** each **Caller** writes their own rules, and what that costs them is not known. **Measured by:** not measured, because `textkit` collects no data about its use.

## Non-goals
- Making a **Slug** unique. Two **Titles** can give the same **Slug**, such as "C++" and "C#", or two long ones that begin with the same **Words**. A **Caller** who needs unique ones must check for that.
- Limiting the length of a **Slug** in percent-encoded form, in which one letter such as "é" takes several characters. Browsers and servers may show or send such letters in that form.
- Rewriting letters in another alphabet, such as "北京" as "beijing".

## User journey
1. The **Caller** passes one **Title** to `slugify`, such as "Hello, World!", and gets back its **Slug**, "hello-world". The **Slug** has the **Title**'s letters and digits in lower case, with a single hyphen in place of any other characters between them. → AC1, AC2

**Alternatives and failures**
- When the **Title** is only digits, such as "2026", the **Caller** gets a **Slug** of the same digits. → AC8
- When the **Slug** would be exactly "new", the **Caller** gets "new-page" instead. → AC9
- When the **Title** has no letters or digits, the **Caller** gets no **Slug** but a `ValueError` that says how many characters the **Title** has. So they can tell an empty **Title** from a long one made only of symbols. → AC5
- When the first **Word** alone is too long for a **Slug**, the **Caller** gets a `ValueError` and no **Slug**. → AC7

## Requirements & acceptance criteria

### AC1 — A Slug is in lower case
- **Given** a **Title** that the **Text Cleaner** doesn't refuse
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** is what the **Text Cleaner** makes of the **Title** put in lower case, except where AC9 gives another

### AC2 — Hyphens join the parts
- **Given** a **Title** that gives more than one run of letters and digits
- **When** the **Caller** calls `slugify` with it
- **Then** the separator between them in the **Slug** is a hyphen

### AC5 — A Title with no letters or digits is refused
- **Given** a **Title** that the **Text Cleaner** refuses because it has no letters or digits
- **When** the **Caller** calls `slugify` with it
- **Then** it raises a `ValueError` whose message starts with "No Slug for this Title:" and then says that the **Title** has no letters or digits and how many characters it has, 0 for an empty one

### AC7 — A Title whose first Word is too long is refused
- **Given** a **Title** that, put in lower case, the **Text Cleaner** refuses because its first **Word** is too long
- **When** the **Caller** calls `slugify` with it
- **Then** it raises a `ValueError` whose message says that the first **Word** is too long and that the limit is 50 characters

### AC8 — A Title of only digits keeps its digits
- **Given** a **Title** of only digits, such as "2026", that the **Text Cleaner** doesn't refuse
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** is the same digits, with nothing added

### AC9 — A Slug is never exactly "new"
- **Given** a **Title** of which the **Text Cleaner**, once it is put in lower case, makes exactly "new", such as "New!"
- **When** the **Caller** calls `slugify` with it
- **Then** the **Slug** is "new-page"

## Decisions
- **D4 — The separator is a hyphen.** Chosen over an underscore, because hyphens are the usual choice in URLs and stay visible in underlined links. **Assumed (headless)**
- **D6 — The function is called `slugify`.** Chosen over `slug` and `title_to_slug`, because other libraries use this name for the same job. **Assumed (headless)**
- **D13 — Only the message in AC5 has to start with "No Slug for this Title:".** Chosen over giving the message in AC7 the same start, because the fixed start was asked for only when a **Title** has no letters or digits. The cost is that a **Caller** can't recognise both refusals by one start. **Assumed (headless)**
- **D14 — A Slug may be only digits.** Chosen over refusing such a **Title** and over adding letters to its **Slug**, because "2026" is a reasonable **Title** and its digits are already readable in a URL. The cost is that such a **Slug** can look like an id number in a **Caller**'s URLs. **Assumed (headless)**
- **D15 — The number in AC5 counts every character of the Title as the Caller passed it, as Python's `len` does.** So spaces, apostrophes and separate accents count too. Chosen over counting without spaces or after any clean-up, because a **Caller** can check the number against their own text, and a **Title** of only spaces differs from an empty one. The cost is that some symbols that look like one, such as a keycap emoji, count as several. **Assumed (headless)**
- **D16 — Only the message in AC5 says how many characters the Title has.** Chosen over adding the number to the message in AC7, because it was asked for only when a **Title** has no letters or digits, and AC7 already gives its own reason and limit. **Assumed (headless)**
- **D17 — "new-page" takes the place of the Slug "new".** In the web app the address `/pages/new` opens the form for creating a page, so nobody could open a page with the **Slug** "new". Chosen over leaving each **Caller** to check for it. The cost is that the **Titles** "New" and "New page" give the same **Slug**.
- **D18 — "new" is the only Slug that is replaced.** Chosen over a longer list of names or one that the **Caller** passes in, because "new" is the only address known to clash. Longer **Slugs** such as "new-york" stay as they are. **Assumed (headless)**
