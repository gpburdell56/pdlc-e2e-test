# Capability 003: Word Count

Summary: Counts the Words in a text, for a Caller who wants to know how long the text is. It covers which Words count, and leaves out a dash that stands on its own.

**Components used:** none

## Goals
- **Outcome:** a **Caller** gets a count of the **Words** in a text that dashes between them don't raise. **Without it:** each **Caller** writes their own count, and what that costs them is not known. **Measured by:** not measured, because `textkit` collects no data about its use.

## Non-goals
- Splitting up text in a script written without spaces, such as Chinese. A run of such text without whitespace is one **Word**.

## User journey
1. The **Caller** passes a text to `word_count`, such as "hello big world", and gets back the number of its **Words**, 3. → AC1

**Alternatives and failures**
- When a dash stands on its own in the text, as in "red - green", the **Caller** gets a count without it, 2. → AC2
- When the text is empty, the **Caller** gets 0. → AC1

## Requirements & acceptance criteria

### AC1 — Words are counted
- **Given** a text
- **When** the **Caller** calls `word_count` with it
- **Then** the result is the number of **Words** in the text, 0 if it has none, without those that AC2 leaves out

### AC2 — A dash on its own is not counted
- **Given** a text with a **Word** made only of one or more dashes, such as "-", "–", "—" or "--"
- **When** the **Caller** calls `word_count` with it
- **Then** the result doesn't include that **Word**

## Decisions
- **D1 — A dash is any character that Unicode lists as dash punctuation (category `Pd`).** This includes the hyphen and the short and long dashes, but not the mathematical minus sign "−". Chosen over the hyphen alone, because writers use the longer dashes in the same place, and over a list of our own, which would need upkeep. **Assumed (headless)**
- **D2 — Several dashes in a row are left out like one.** Chosen over leaving out only a single dash, because "--" is a common way to type a long dash. **Assumed (headless)**
- **D3 — Only dashes are left out; other symbols on their own, such as "&", count.** Chosen over leaving out every **Word** without a letter or digit, because only the dash was asked for. **Assumed (headless)**
