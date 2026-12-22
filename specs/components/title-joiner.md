# Component: Title Joiner

Summary: Joins the letters and digits of a Title into one name, with a separator in place of everything else and a length limit. It is shared so that a Slug and a File Name treat accents, symbols and long Titles the same way.

## Interface

`join_title(title: str, separator: str, max_length: int) -> str`

- `title` is the Title, in the letter case that the result must have.
- `separator` is one character that is not a letter or digit, such as `-` or `_`.
- `max_length` is the largest number of characters the result may have. It is 1 or more.

The function raises no error of its own. The capability that uses it decides what an empty result means.

## Guarantees

### G1 — Letters and digits are kept as they are
- **Given** a Title with letters or digits
- **When** a capability joins it
- **Then** the result has the Title's letters and digits in the same order and the same letter case, up to the length limit in G5

### G2 — Everything else becomes a single separator
- **Given** a Title with other characters, such as spaces, punctuation, underscores or symbols
- **When** a capability joins it
- **Then** each unbroken run of those characters between two letters or digits is one separator, up to the length limit in G5
- **And** the result has no separator at its start or end

### G3 — Letters of every language are kept
- **Given** a Title with accented letters or letters from outside the English alphabet
- **When** a capability joins it
- **Then** the result keeps those letters, with the accents and vowel signs that belong to them, up to the length limit in G5
- **And** two Titles that differ only in how the computer stores the same accented letter give the same result

### G4 — A Title with no letters or digits gives an empty result
- **Given** a Title with no letters or digits, such as an empty one or one with only punctuation
- **When** a capability joins it
- **Then** the result is an empty string

### G5 — The result keeps to the length limit
- **Given** a Title whose result, made by G1 to G3 with no length limit, would have more characters than the limit
- **When** a capability joins it
- **Then** the result ends just before a separator of that longer result: the last separator that leaves no more characters in front of it than the limit allows
- **And** when no separator does, the result is the start of that longer result, exactly as long as the limit

## Decisions
- **D1 — Keep the letters of every language.** Chosen over keeping only the English alphabet, and over replacing accented letters with plain ones, because a Title such as `日本語` has letters and must not come out empty. Web addresses and the names of files can both hold such letters. **Assumed (headless)**
- **D2 — An apostrophe becomes a separator like any other character.** `don't panic` gives `don-t-panic` with a hyphen as separator. Chosen over dropping apostrophes to give `dont-panic`, because one rule for every character is easier to predict. **Assumed (headless)**
- **D3 — Every character Unicode classes as a letter or a number counts as a letter or digit.** This includes characters such as `²` and `½`. Chosen over counting only the digits 0 to 9 and their equivalents in other scripts, because it is the standard library's own rule. **Assumed (headless)**
- **D4 — A long result is cut at a separator, whatever character of the Title it stands for.** Chosen over cutting only where the Title has whitespace, because one rule is easier to predict and keeps more of a Title such as `state-of-the-art`. The cost is that a result can end in `don` when the Title has `don't` there. **Assumed (headless)**
- **D5 — When there is no separator to cut at, the result is cut at exactly the limit.** Chosen over a longer result, because the limit must always hold. Chosen over an error, because a long Title in a language written without spaces, such as Japanese, must not be refused. The cut can separate the last letter from a vowel sign or accent stored as its own character. This is accepted because the cut already falls inside a longer run of letters, and one plain rule never gives an empty result. **Assumed (headless)**
- **D6 — The limit counts the characters of the result as Python's `len` does.** Chosen over counting bytes, because it is what a Caller sees and can check, and it treats every language alike. **Assumed (headless)**
- **D7 — The letter case is the using capability's choice.** A capability that wants lower case passes the Title in lower case. Chosen over a parameter that sets the letter case, because the component then has one job less. **Assumed (headless)**

## Implementation

`join_title` lives in its own module, `textkit/title_joiner.py`, and uses `unicodedata` from the standard library. It is not offered to Callers: `textkit/__init__.py` imports it for the capabilities below.

1. It puts the Title in Unicode's composed form (NFC), so that the same accented letter is always stored the same way.
2. It goes through the characters in order. It keeps each one that `str.isalnum()` accepts. It also keeps a combining mark (a Unicode category that starts with `M`) that directly follows a kept character, because `str.isalnum()` rejects the vowel signs of scripts such as Hindi.
3. It writes one separator in place of each run of other characters between two kept ones.
4. If the result is longer than `max_length`, it cuts it before the last separator among the first `max_length + 1` characters, or at `max_length` characters if there is none there.

**Risks**
- A regular expression with `\w` looks like a shorter way to do step 2, but it splits a Title at Hindi vowel signs and keeps underscores.
- Step 4 looks one character past the limit: a separator there means that the characters before it end cleanly and all fit.
- The length is measured on the finished result, not on the Title: NFC can change the number of characters. Lower case can too, so a capability changes the letter case before it calls `join_title`, not after.

| G | Test location | Code |
| --- | --- | --- |
| G1 | `tests/test_title_joiner.py` | `join_title` in `textkit/title_joiner.py` |
| G2 | `tests/test_title_joiner.py` | `join_title` in `textkit/title_joiner.py` |
| G3 | `tests/test_title_joiner.py` | `join_title` in `textkit/title_joiner.py` |
| G4 | `tests/test_title_joiner.py` | `join_title` in `textkit/title_joiner.py` |
| G5 | `tests/test_title_joiner.py` | `join_title` in `textkit/title_joiner.py` |

## Used by
- `specs/001-slugs/spec.md`
- `specs/002-file-names/spec.md`
