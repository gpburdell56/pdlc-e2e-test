# Component: Text Cleaner

Summary: Turns a text into its first Words, at most 50 characters long, with only letters and digits kept and one separator between them. It is shared so that a Slug and a File Name treat accents, symbols and length the same way.

## Guarantees
The capability that uses the **Text Cleaner** gives it a text and a separator of one character, such as a hyphen.

### G1 — Letters and digits are kept as they are
- **Given** a text with letters or digits of any script
- **When** a capability has it cleaned
- **Then** the result has those letters and digits in the same order, up to where G5 ends it, with their letter case, accents and vowel signs kept

### G2 — Everything else becomes single separators
- **Given** a text with other characters, such as spaces, punctuation, symbols, hyphens or underscores
- **When** a capability has it cleaned
- **Then** each run of them between two letters or digits that the result keeps becomes one separator, and the result neither starts nor ends with a separator

### G3 — How an accented letter is stored makes no difference
- **Given** two texts that differ only in how Unicode stores an accented letter: as one character, or as a letter and a separate accent
- **When** a capability has each cleaned
- **Then** both give the same result, with the accented letter as one character where Unicode has one

### G4 — Apostrophes are left out
- **Given** a text with a straight (`'`) or curly (`’`) apostrophe
- **When** a capability has it cleaned
- **Then** the result is the same as if the apostrophe weren't there

### G5 — The result has at most 50 characters and never part of a Word
- **Given** a text that would give a result of more than 50 characters, separators included, and that G7 doesn't refuse
- **When** a capability has it cleaned
- **Then** the result is made from the text's first **Words**, as many as fit in 50 characters, and ends before the first **Word** that doesn't fit

### G6 — A text with no letters or digits is refused
- **Given** a text with no letters or digits, an empty one included
- **When** a capability has it cleaned
- **Then** the capability gets no result and can tell that this is the reason

### G7 — A text whose first Word is too long is refused
- **Given** a text whose first **Word** with a letter or digit would by itself give a result of more than 50 characters
- **When** a capability has it cleaned
- **Then** the capability gets no result and can tell that this is the reason

## Decisions
- **D1 — Letters and digits of every script count, and stay as they are.** Chosen over keeping only a–z and 0–9, because "北京" has letters and so must not be refused, and over rewriting them as a–z, because the Python standard library can't do that for every script. **Assumed (headless)**
- **D2 — Accents are kept, so "Café" keeps its "é".** Chosen over removing them, because in some languages the accent makes a different letter. **Assumed (headless)**
- **D3 — A letter or digit is what Python's `str.isalpha` or `str.isdigit` accepts.** So "²" is a digit, but "½" and "™" are neither. Chosen over `str.isalnum`, which also accepts fractions, and over a list of our own, which would need upkeep. **Assumed (headless)**
- **D4 — Apostrophes are left out.** Chosen over treating them like other punctuation, because "dont-stop" reads better than "don-t-stop". **Assumed (headless)**
- **D5 — Every Unicode combining mark that follows a letter belongs to that letter and is kept.** Accents and vowel signs are such marks. A mark anywhere else, such as in a keycap emoji, counts as one of the other characters. Chosen over a list of the marks to keep, which would need upkeep for every script. The cost is that a rare invisible mark after a letter, such as one that asks for emoji style, stays in the result. **Assumed (headless)**
- **D6 — The limit is always 50, and neither a capability nor a Caller can change it.** Chosen over an optional limit, because one fixed limit keeps every result consistent. It is also short enough for the name of a file: 50 characters take at most 200 bytes, and common file systems allow about 255. **Assumed (headless)**
- **D7 — A long result ends only between two Words of the text.** Chosen over ending it at any separator, because "3.14" and "mother-in-law" are each one **Word**, and "3" or "mother-in" would be half of it. The cost is that some results are shorter than they could be. **Assumed (headless)**
- **D8 — A first Word that is too long is refused.** Chosen over cutting that **Word** and over going past 50 characters, because each breaks half of the rule. The cost is that a long text in a script written without spaces, such as Chinese, can be refused; the **Caller** can then give a shorter one or add spaces. **Assumed (headless)**
- **D9 — The limit counts Unicode characters, as Python's `len` does.** Chosen over counting bytes or the percent-encoded form, because a **Caller** can check it easily and it treats every script the same. A vowel sign or accent stored as its own character counts as one. **Assumed (headless)**
- **D10 — A result ends at the first Word that doesn't fit, even if a later one would.** Chosen over filling the space with a later, shorter **Word**, because leaving out one in the middle can change the meaning. **Assumed (headless)**

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
