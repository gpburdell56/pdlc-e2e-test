import re


def slugify(title: str) -> str:
    """Turn a title into a URL slug: lowercase ASCII letters and digits joined by single hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
