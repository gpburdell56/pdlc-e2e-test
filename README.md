# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

## Public functions

- `word_count(text)` — counts the whitespace-separated words in a text.
- `slugify(title)` — turns a title into a URL slug of lowercase ASCII letters and digits joined by hyphens, at most 50 characters and cut after a whole word; raises `ValueError` if nothing is left.
- `safe_file_name(title, existing_names, extension)` — turns a title into a file name of ASCII letters and digits joined by underscores, case kept, at most 50 characters before the optional extension, with the lowest free `_2`, `_3`, … suffix when the name matches an existing name ignoring case; raises `ValueError` if nothing is left or the extension is not ASCII letters and digits.

Throwaway repo for end-to-end tests of the bootstrap APM package.
