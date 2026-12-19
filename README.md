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

Throwaway repo for end-to-end tests of the bootstrap APM package.
