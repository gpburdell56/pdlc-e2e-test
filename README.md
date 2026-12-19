# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

Functions, all importable from `textkit`:

- `word_count(text)` counts whitespace-separated words.
- `slugify(title, max_length=50)` turns a title into a URL slug: `slugify("Crème Brûlée!")` gives `"creme-brulee"`. The slug is at most 50 characters by default, cut on a whole slug part (the runs of letters and digits between hyphens); a first slug part longer than the limit is cut at the limit. Pass `max_length` for another limit, or `max_length=None` for no limit. It raises `ValueError` if the title has no letters or digits that can make a slug or `max_length` is below 1, and `TypeError` if the title isn't a `str` or `max_length` isn't an `int` or `None`.

Throwaway repo for end-to-end tests of the bootstrap APM package.
