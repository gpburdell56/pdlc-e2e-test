# Capability 003: Word Count

Summary: Counts the Words in a Text, so that a Caller knows how long the Text is. A Dash that stands on its own is not counted.

## Goals
- A Caller gets the number of Words in a Text with one function call.
- A Dash used as punctuation between Words doesn't raise the number.

## Non-goals
- Leaving out other symbols that stand on their own, such as `&` or `+`.
- Counting Words in languages that don't put spaces between them, such as Chinese.

## User journey
1. **Caller** passes one Text to the function and gets back the number of Words in it → AC1

**Alternatives and failures**
- When the Text has Dashes that stand on their own, the **Caller** gets a number that leaves them out → AC2
- When the Text has no Words, the **Caller** gets 0 → AC1, AC2

## Requirements & acceptance criteria

### AC1 — Every Word is counted
- **Given** a Text
- **When** the Caller asks for its number of Words
- **Then** the Caller gets the number of Words in the Text, which is 0 when it has none

### AC2 — A Dash on its own is not counted
- **Given** a Text with one or more runs of Dashes that have whitespace, or the start or end of the Text, on both sides
- **When** the Caller asks for its number of Words
- **Then** those Dashes add nothing to the number
- **And** a Dash joined to a character that is not a Dash, as in `well-known` or `-5`, leaves that Word counted as one

## Decisions
- **D1 — Every kind of Dash is left out, not only the hyphen on the keyboard.** Chosen over the hyphen alone, because writers also put longer ones, such as `–` and `—`, between Words. The mathematical minus sign `−` is not a Dash, because Unicode lists it as a mathematical symbol. **Assumed (headless)**
- **D2 — Several Dashes in a row, such as `--`, are left out too.** Chosen over leaving out only a single Dash, because people type `--` to stand for `—`. **Assumed (headless)**
- **D3 — Other symbols that stand on their own still count as Words.** Chosen over counting only runs with a letter or digit, because the request is about Dashes only, and a symbol such as `&` is often read aloud, as "and". **Assumed (headless)**

## Implementation

**Components used:** none

`word_count(text: str) -> int` lives in `textkit/__init__.py`. It splits the Text at whitespace and counts the parts that have at least one character outside the Unicode category `Pd`, which holds the Dashes.

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | `tests/test_word_count.py` | `word_count` in `textkit/__init__.py` |
| AC2 | `tests/test_word_count.py` | `word_count` in `textkit/__init__.py` |
