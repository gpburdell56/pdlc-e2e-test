# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

## Functions

- `word_count(text)` counts whitespace-separated words: `word_count("hello big world")` → `3`
- `slugify(title)` turns a Title into a Slug: `slugify("Hello, World!")` → `"hello-world"`. Raises `ValueError`, with the Title in its message, if the Title has no ASCII letters or digits.
  - With `max_length`, the Slug is capped at whole groups: `slugify("A Very Long Title About Slugs", max_length=12)` → `"a-very-long"`. Raises `ValueError` if `max_length` is below 1.
- `safe_filename(title)` turns a Title into a File name that keeps letter case: `safe_filename("Café Menu: 2026!", extension=".md")` → `"Cafe_Menu_2026.md"`. Raises `ValueError` if the Title has no ASCII letters or digits, or if the extension isn't empty or like `.md`.
  - With `existing`, a name that is taken (ignoring letter case) or is a Windows device name such as `CON` gets the smallest free number: `safe_filename("Report", existing=["report.md"], extension=".md")` → `"Report_2.md"`.
  - With `max_length`, the whole File name is capped at whole groups, extension and number included. Raises `ValueError` if `max_length` is below 1 or no free name fits.

Throwaway repo for end-to-end tests of the bootstrap APM package.
