# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

Functions, all importable from `textkit`:

- `word_count(text)` counts whitespace-separated words.
- `slugify(title, max_length=50)` turns a title into a URL slug: `slugify("Crème Brûlée!")` gives `"creme-brulee"`. The slug is at most 50 characters by default, cut on a whole slug part (the runs of letters and digits between hyphens); a first slug part longer than the limit is cut at the limit. Pass `max_length` for another limit, or `max_length=None` for no limit. It raises `ValueError` if the title has no letters or digits that can make a slug or `max_length` is below 1, and `TypeError` if the title isn't a `str` or `max_length` isn't an `int` or `None`.
- `safe_filename(title, *, taken=(), extension="", max_length=50)` turns a title into a file name that is safe on common file systems: `safe_filename("Crème Brûlée!", extension=".pdf")` gives `"Creme_Brulee.pdf"`. Letter case is kept and runs of letters and digits are joined by underscores. `extension` is `""` or a `.` followed by letters and digits (`".pdf"`, `".tar.gz"`), added as given. If the name is in `taken` (any iterable of the names already in the folder, compared with letter case ignored) or is a Windows device name such as `CON`, it adds `_2`, `_3`, … before the extension, using the first free number. The whole file name, number and extension included, is at most 50 characters by default, cut on a whole part of the title; pass `max_length` for another limit, or `max_length=None` for no limit. It raises `ValueError` if the title has no letters or digits, the extension isn't valid, or `max_length` is below 1 or leaves no room for the title, and `TypeError` if an argument has the wrong type.

Throwaway repo for end-to-end tests of the bootstrap APM package.
