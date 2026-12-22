# Capability 001: Slugs

Summary: Turns a Title into a Slug, so that a Caller can use it in a web address. It keeps the letters and digits of any language, limits the Slug to 50 characters, and refuses a Title that has no letters or digits.

## Goals
- A Caller gets a readable Slug from a Title with one function call.
- A Caller never gets an empty Slug.
- A Caller never gets a Slug longer than 50 characters.

## Non-goals
- Making a Slug unique among other pages. Two long Titles that start the same way can give the same Slug.
- Letting a Caller choose another length limit.
- Replacing letters with ones from the English alphabet, or with the `%` codes that some web addresses use for them (such as `%C3%A9` for `é`).

## User journey
1. **Caller** passes one Title to the function and gets back one Slug, both as strings → AC1
2. **Caller** gets back a Slug in lower case, with single hyphens between its parts → AC1, AC2
3. **Caller** puts the Slug in a web address.

**Alternatives and failures**
- When the Title is not in English, the **Caller** gets a Slug in the Title's own letters → AC3
- When the Title has no letters or digits, the **Caller** gets a `ValueError` → AC4
- When the Title is too long for a Slug of 50 characters, the **Caller** gets a Slug made from the start of the Title → AC5

## Requirements & acceptance criteria

### AC1 — Letters and digits are kept in lower case
- **Given** a Title with letters or digits
- **When** the Caller asks for its Slug
- **Then** the Slug has the Title's letters and digits in the same order, with every letter in lower case, up to the length limit in AC5

### AC2 — Everything else becomes a single hyphen
- **Given** a Title with other characters, such as spaces, punctuation, underscores or symbols
- **When** the Caller asks for its Slug
- **Then** each unbroken run of those characters between two letters or digits is one hyphen, up to the length limit in AC5
- **And** the Slug has no hyphen at its start or end

### AC3 — Letters of every language are kept
- **Given** a Title with accented letters or letters from outside the English alphabet
- **When** the Caller asks for its Slug
- **Then** the Slug keeps those letters, with the accents and vowel signs that belong to them, up to the length limit in AC5
- **And** two Titles that differ only in how the computer stores the same accented letter give the same Slug

### AC4 — A Title with no letters or digits is refused
- **Given** a Title with no letters or digits, such as an empty one or one with only punctuation
- **When** the Caller asks for its Slug
- **Then** the Caller gets a `ValueError` whose message starts with `No Slug for this Title:`
- **And** the rest of the message says that the Title has no letters or digits

### AC5 — A Slug has at most 50 characters
- **Given** a Title whose Slug, made by AC1 to AC3 with no length limit, would have more than 50 characters
- **When** the Caller asks for its Slug
- **Then** the Slug ends just before a hyphen of that longer Slug: the last hyphen that leaves at most 50 characters in front of it
- **And** when no hyphen does, the Slug is the first 50 characters of that longer Slug

## Decisions
- **D1 — Keep the letters of every language.** Chosen over keeping only the English alphabet, and over replacing accented letters with plain ones, because a Title such as `日本語` has letters and must not be refused. Browsers accept such letters in a web address. **Assumed (headless)**
- **D2 — An apostrophe becomes a hyphen like any other character.** `Don't panic` gives `don-t-panic`. Chosen over dropping apostrophes to give `dont-panic`, because one rule for every character is easier to predict. **Assumed (headless)**
- **D3 — Every character Unicode classes as a letter or a number counts as a letter or digit.** This includes characters such as `²` and `½`. Chosen over counting only the digits 0 to 9 and their equivalents in other scripts, because it is the standard library's own rule. **Assumed (headless)**
- **D4 — The function is `slugify(title: str) -> str`.** Chosen over `slug` and `title_to_slug` because `slugify` is the usual name for this in Python libraries. **Assumed (headless)**
- **D5 — A Title with no letters or digits raises a `ValueError`.** Chosen over returning an empty Slug or a stand-in such as `untitled`, because either would give the Caller a web address that doesn't name the page.
- **D6 — A long Slug is cut at a hyphen, wherever that hyphen came from.** Chosen over cutting only where the Title has whitespace, because one rule is easier to predict and keeps more of a Title such as `state-of-the-art`. The cost is that a Slug can end in `don` when the Title has `don't` there. **Assumed (headless)**
- **D7 — When the first 50 characters have no hyphen to cut at, the Slug is cut at exactly 50.** Chosen over returning a longer Slug, because the limit must always hold. Chosen over a `ValueError`, because a long Title in a language written without spaces, such as Japanese, must not be refused. The cut can separate the last letter from a vowel sign or accent stored as its own character. This is accepted because the cut already falls inside a longer run of letters, and one plain rule never gives an empty Slug. **Assumed (headless)**
- **D8 — The limit counts the characters of the Slug as Python's `len` does.** Chosen over counting bytes or `%` codes, because it is what a Caller sees and can check, and it treats every language alike. **Assumed (headless)**
- **D9 — The limit is always 50.** Chosen over a parameter that sets it, because no Caller needs another limit. **Assumed (headless)**
- **D10 — After `No Slug for this Title:`, the error message gives the reason, not the Title.** Chosen over repeating the Title there, because a refused Title is often empty or only spaces, and the reason tells the Caller what to fix. **Assumed (headless)**

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`. It uses `unicodedata` from the standard library.

1. It puts the Title in lower case, then in Unicode's composed form (NFC), so that the same accented letter is always stored the same way.
2. It goes through the characters in order. It keeps each one that `str.isalnum()` accepts. It also keeps a combining mark (a Unicode category that starts with `M`) that directly follows a kept character, because `str.isalnum()` rejects the vowel signs of scripts such as Hindi.
3. It writes one hyphen in place of each run of other characters between two kept ones.
4. If it kept nothing, it raises `ValueError("No Slug for this Title: it has no letters or digits")`.
5. If the result has more than 50 characters, it cuts it before the last hyphen among the first 51 characters, or at 50 characters if there is none there.

**Risks**
- A regular expression with `\w` looks like a shorter way to do step 2, but it splits a Title at Hindi vowel signs and keeps underscores.
- Step 5 looks at 51 characters, not 50: a hyphen in place 51 means that the first 50 characters end cleanly and all fit.
- The length is measured on the finished Slug, not on the Title: lower case and NFC can change the number of characters.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC5 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
