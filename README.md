# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

## Functions

- `word_count(text)` counts whitespace-separated words: `word_count("hello big world")` → `3`
- `slugify(title)` turns a Title into a Slug: `slugify("Hello, World!")` → `"hello-world"`. Raises `ValueError`, with the Title in its message, if the Title has no ASCII letters or digits.
  - With `max_length`, the Slug is capped at whole groups: `slugify("A Very Long Title About Slugs", max_length=12)` → `"a-very-long"`. Raises `ValueError` if `max_length` is below 1.

Throwaway repo for end-to-end tests of the bootstrap APM package.
