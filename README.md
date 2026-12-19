# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

Functions, all importable from `textkit`:

- `word_count(text)` counts whitespace-separated words.
- `slugify(title)` turns a title into a URL slug: `slugify("Crème Brûlée!")` gives `"creme-brulee"`. It raises `ValueError` if the title has no letters or digits that can make a slug, and `TypeError` if it isn't a `str`.

Throwaway repo for end-to-end tests of the bootstrap APM package.
