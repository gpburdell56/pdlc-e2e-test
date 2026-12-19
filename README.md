# textkit
Tiny text utilities. Run tests with `python3 -m unittest`.

## `slugify(title: str) -> str`
Turns a title into a URL-safe slug: lowercase ASCII letters and digits, in runs joined by single hyphens. Accented letters become plain ASCII (`ß` → `ss`); every other character, including letters with no ASCII form, only separates runs. The slug is never shortened.

```python
from textkit import slugify
slugify("Café: Hello, World!")  # "cafe-hello-world"
```

- Raises `ValueError` if the title has no letters or digits that can appear in a slug (e.g. `""`, `"!!!"`, `"日本"`).
- Raises `TypeError` if the title is not a `str`.

Throwaway repo for end-to-end tests of the bootstrap APM package.
