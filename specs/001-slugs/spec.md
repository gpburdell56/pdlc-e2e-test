# Capability 001: Slugs

Summary: Turns a Title into a Slug, so that a Caller can use it in a web address. It keeps the letters and digits of any language, and refuses a Title that has none.

## Goals
- A Caller gets a readable Slug from a Title with one function call.
- A Caller never gets an empty Slug.

## Non-goals
- Making a Slug unique among other pages.
- Limiting the length of a Slug.
- Replacing letters with ones from the English alphabet, or with the `%` codes that some web addresses use for them (such as `%C3%A9` for `é`).

## User journey
1. **Caller** passes a Title to the function → AC1
2. **Caller** gets back a Slug in lower case, with single hyphens between its parts → AC1, AC2
3. **Caller** puts the Slug in a web address.

**Alternatives and failures**
- When the Title is not in English, the **Caller** gets a Slug in the Title's own letters → AC3
- When the Title has no letters or digits, the **Caller** gets a `ValueError` → AC4

## Requirements & acceptance criteria

### AC1 — Letters and digits are kept in lower case
- **Given** a Title with letters or digits
- **When** the Caller asks for its Slug
- **Then** the Slug has the Title's letters and digits in the same order, with every letter in lower case

### AC2 — Everything else becomes a single hyphen
- **Given** a Title with other characters, such as spaces, punctuation, underscores or symbols
- **When** the Caller asks for its Slug
- **Then** each unbroken run of those characters between two letters or digits is one hyphen
- **And** the Slug has no hyphen at its start or end

### AC3 — Letters of every language are kept
- **Given** a Title with accented letters or letters from outside the English alphabet
- **When** the Caller asks for its Slug
- **Then** the Slug keeps those letters, with the accents and vowel signs that belong to them
- **And** two Titles that differ only in how the computer stores the same accented letter give the same Slug

### AC4 — A Title with no letters or digits is refused
- **Given** a Title with no letters or digits, such as an empty one or one with only punctuation
- **When** the Caller asks for its Slug
- **Then** the Caller gets a `ValueError` whose message says that the Title has no letters or digits

## Decisions
- **D1 — Keep the letters of every language.** Chosen over keeping only the English alphabet, and over replacing accented letters with plain ones, because a Title such as `日本語` has letters and must not be refused. Browsers accept such letters in a web address. **Assumed (headless)**
- **D2 — An apostrophe becomes a hyphen like any other character.** `Don't panic` gives `don-t-panic`. Chosen over dropping apostrophes to give `dont-panic`, because one rule for every character is easier to predict. **Assumed (headless)**
- **D3 — Every character Unicode classes as a letter or a number counts as a letter or digit.** This includes characters such as `²` and `½`. Chosen over counting only the digits 0 to 9 and their equivalents in other scripts, because it is the standard library's own rule. **Assumed (headless)**
- **D4 — The function is `slugify(title: str) -> str`.** Chosen over `slug` and `title_to_slug` because `slugify` is the usual name for this in Python libraries. **Assumed (headless)**
- **D5 — A Title with no letters or digits raises a `ValueError`.** Chosen over returning an empty Slug or a stand-in such as `untitled`, because either would give the Caller a web address that doesn't name the page.

## Implementation

**Components used:** none

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`. It uses `unicodedata` from the standard library.

1. It puts the Title in lower case, then in Unicode's composed form (NFC), so that the same accented letter is always stored the same way.
2. It goes through the characters in order. It keeps each one that `str.isalnum()` accepts. It also keeps a combining mark (a Unicode category that starts with `M`) that directly follows a kept character, because `str.isalnum()` rejects the vowel signs of scripts such as Hindi.
3. It writes one hyphen in place of each run of other characters between two kept ones.
4. If it kept nothing, it raises `ValueError("title has no letters or digits")`.

**Risk:** a regular expression with `\w` looks like a shorter way to do step 2, but it splits a Title at Hindi vowel signs and keeps underscores.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
