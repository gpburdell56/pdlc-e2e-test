# Capability 001: Slugs

Summary: Turns a Title into a Slug, so that a Caller can use it in a web address. It keeps the letters and digits of any language, limits the Slug to 50 characters, never gives the Slug `new`, and refuses a Title that has no letters or digits.

## Goals
- A Caller gets a readable Slug from a Title with one function call.
- A Caller never gets an empty Slug.
- A Caller never gets a Slug longer than 50 characters.
- A Caller never gets the Slug `new`, which would lead to the web app's form for creating a page.
- A Caller whose Title is refused can tell an empty Title from a long one made only of symbols.

## Non-goals
- Making a Slug unique among other pages. Two long Titles that start the same way can give the same Slug.
- Letting a Caller choose another length limit.
- Replacing letters with ones from the English alphabet, or with the `%` codes that some web addresses use for them (such as `%C3%A9` for `é`).

## User journey
1. **Caller** passes one Title to the function and gets back one Slug, both as strings → AC1
2. **Caller** gets back a Slug in lower case, with single hyphens between its parts → AC1, AC2
3. **Caller** puts the Slug in a web address.

**Alternatives and failures**
- When the Title is not in English, the **Caller** gets a Slug in the Title's own letters, in lower case → AC1, AC3
- When the Title has no letters or digits, the **Caller** gets a `ValueError` that says so and says how many characters the Title has → AC4
- When the Title is too long for a Slug of 50 characters, the **Caller** gets a Slug made from the start of the Title → AC5
- When the Title would give the Slug `new`, the **Caller** gets `new-page` → AC6

## Requirements & acceptance criteria

### AC1 — Letters and digits are kept in lower case
- **Given** a Title with letters or digits
- **When** the Caller asks for its Slug
- **Then** the Slug is what the Title Joiner makes from the Title in lower case, with the separator in AC2 and the length limit in AC5, except where AC6 replaces it

### AC2 — The separator is a hyphen
- **Given** a Title with characters that the Title Joiner replaces with a separator
- **When** the Caller asks for its Slug
- **Then** the separator in the Slug is a hyphen

### AC3 — Lower case applies to the letters of every language
- **Given** a Title with accented capitals or capitals from outside the English alphabet
- **When** the Caller asks for its Slug
- **Then** those letters are in lower case too
- **And** two Titles that differ only in how the computer stores the same accented letter give the same Slug

### AC4 — A Title with no letters or digits is refused
- **Given** a Title for which the Title Joiner gives an empty result
- **When** the Caller asks for its Slug
- **Then** the Caller gets a `ValueError` whose message starts with `No Slug for this Title:`
- **And** the rest of the message says that the Title has no letters or digits
- **And** the message ends with `(number of characters: N)`, where `N` is the number of characters in the Title as the Caller passed it, spaces included

### AC5 — A Slug has at most 50 characters
- **Given** a Title that is too long for a Slug of 50 characters
- **When** the Caller asks for its Slug
- **Then** the Title Joiner shortens it to at most 50 characters, counted in the finished Slug

### AC6 — A Slug is never exactly `new`
- **Given** a Title for which AC1 to AC5 give exactly `new`
- **When** the Caller asks for its Slug
- **Then** the Slug is `new-page`

## Decisions
- **D4 — The function is `slugify(title: str) -> str`.** Chosen over `slug` and `title_to_slug` because `slugify` is the usual name for this in Python libraries. **Assumed (headless)**
- **D5 — A Title with no letters or digits raises a `ValueError`.** Chosen over returning an empty Slug or a stand-in such as `untitled`, because either would give the Caller a web address that doesn't name the page.
- **D9 — The limit is always 50.** Chosen over a parameter that sets it, because no Caller needs another limit. **Assumed (headless)**
- **D10 — After `No Slug for this Title:`, the error message gives the reason and the Title's number of characters, not the Title.** Chosen over repeating the Title there, because a refused Title is often empty or only spaces, and the reason tells the Caller what to fix. Chosen over the reason alone, because the number tells an empty Title from a long one made only of symbols. **Assumed (headless)**
- **D11 — The number counts every character of the Title as the Caller passed it, as Python's `len` does.** Chosen over leaving out spaces, because a Title of only spaces would then look empty. Chosen over counting after the Title is put in lower case or its accents are stored in one form, because the Caller can check the number against their own Title. **Assumed (headless)**
- **D12 — The message gives the number as `(number of characters: 3)`.** Chosen over `it has 3 characters`, because one form reads correctly for 0, 1 and more. **Assumed (headless)**
- **D13 — A Title that would give the Slug `new` gives `new-page`.** In the web app, the address `/pages/new` opens the form for creating a page, so nobody could open a page with the Slug `new`. The Titles `New` and `New page` then give the same Slug, which the Non-goals allow.
- **D14 — The rule looks at the finished Slug, after it is shortened.** Chosen over looking at the Title, because a long Title such as `New`, a space and an unbroken run of 50 letters is also shortened to `new`. **Assumed (headless)**

## Implementation

**Components used:** [Title Joiner](../components/title-joiner.md)

`slugify(title: str) -> str` lives in `textkit/__init__.py`, next to `word_count`.

1. It puts the Title in lower case, then calls `join_title` with it, `-` and 50. Lower case comes first because it can change the number of characters.
2. If the result is empty, it raises a `ValueError`. For the Title `?!*` the message is `No Slug for this Title: it has no letters or digits (number of characters: 3)`. The number is `len` of the `title` parameter, not of the lower-case copy that step 1 makes.
3. If the result is exactly `new`, it returns `new-page`.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC2 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC3 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC4 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC5 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
| AC6 | `tests/test_slugify.py` | `slugify` in `textkit/__init__.py` |
