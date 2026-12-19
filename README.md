# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

## `slugify(title: str, *, max_length: int | None = 50) -> str`
Turns a title into a URL-safe slug: lowercase ASCII letters and digits, in runs joined by single hyphens. Accented letters become plain ASCII (`ß` → `ss`); every other character, including letters with no ASCII form, only separates runs.

A slug is at most 50 characters by default. A longer slug keeps as many whole parts (runs) from the start as fit, so it never ends in a cut word or a trailing hyphen; only a first part that is itself longer than the limit is cut at the limit. Pass the keyword-only `max_length` for a different limit, or `max_length=None` for no limit.

```python
from textkit import slugify
slugify("Café: Hello, World!")              # "cafe-hello-world"
slugify("ab cd ef", max_length=6)           # "ab-cd"
slugify("abcdef ghi", max_length=3)         # "abc"
slugify("a long title", max_length=None)    # "a-long-title", never shortened
```

- Raises `ValueError` if the title has no letters or digits that can appear in a slug (e.g. `""`, `"!!!"`, `"日本"`). The message includes the title, e.g. `title has no letters or digits that can appear in a slug: '!!!'`.
- Raises `TypeError` if the title is not a `str`.
- Raises `TypeError` if `max_length` is not an `int` or `None` (`bool` included), e.g. `max_length must be an int or None, not str`.
- Raises `ValueError` if `max_length` is below 1, e.g. `max_length must be at least 1, not 0`. This is checked before the title's content.

## `safe_filename(title: str, existing: Iterable[str] = (), *, extension: str = "", max_length: int | None = 50) -> str`
Turns a title into a file name that is safe on common file systems and free in the target folder. It cleans accents and symbols exactly as `slugify` does, but keeps the title's case and joins runs with single underscores, then appends `extension` exactly as given. The function is pure: you list the folder and pass its names as `existing` (any iterable of `str`, such as a list or a generator; it is read once).

If the name matches one of `existing` (compared after `casefold()`, so `Report.md` and `report.md` match), or its part before the extension is a name Windows reserves (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, in any case), the first free suffix of `_2`, `_3`, … is added before the extension. Names with another extension don't count as a match.

The whole file name, suffix and extension included, is at most 50 characters by default. The runs are cut as in `slugify`: as many whole runs as fit, or the first run cut at the limit. Pass the keyword-only `max_length` for a different limit, or `max_length=None` for no limit.

```python
from textkit import safe_filename
safe_filename("Café: Hello, World!")                           # "Cafe_Hello_World"
safe_filename("Café: Hello, World!", extension=".md")          # "Cafe_Hello_World.md"
safe_filename("report", ["Report.md"], extension=".md")        # "report_2.md"
safe_filename("report", ["report.txt"], extension=".md")       # "report.md"
safe_filename("Con", extension=".txt")                         # "Con_2.txt"
safe_filename("ab cd ef", max_length=5)                        # "ab_cd"
```

- Raises `ValueError` if the title has no letters or digits that can appear in a file name (e.g. `""`, `"!!!"`, `"日本"`). The message includes the title, e.g. `title has no letters or digits that can appear in a file name: '!!!'`.
- Raises `ValueError` if `max_length` leaves no room for the runs once the suffix and extension are taken off, e.g. `no free file name fits in max_length 3`.
- Raises `ValueError` if `extension` is not `""` and not one or more parts that are each a dot followed by ASCII letters and digits (`".md"`, `".TXT"` and `".tar.gz"` are fine; `"md"`, `"."` and `".m/d"` are not), e.g. `extension must be empty or a dot followed by ASCII letters and digits, not 'md'`.
- Raises `TypeError` if the title is not a `str` (`title must be a str, not int`), if `existing` is a single `str` or can't be iterated (`existing must be an iterable of str, not str`), if `existing` holds anything but `str` (`existing must hold only str, not int`), or if `extension` is not a `str` (`extension must be a str, not NoneType`).
- Raises `TypeError` or `ValueError` for a `max_length` that is not `None` or an `int` of at least 1, with the same messages as `slugify`.
- Every argument is checked before the title's content.

Throwaway repo for end-to-end tests of the bootstrap APM package.
