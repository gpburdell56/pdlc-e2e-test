import re
import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug: lowercase ASCII letter and digit runs joined by hyphens.

    Raises TypeError if title is not a str, and ValueError if it has no letters
    or digits that can appear in a slug.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    decomposed = unicodedata.normalize("NFKD", title.casefold())
    folded = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    runs = re.findall(r"[a-z0-9]+", folded)
    if not runs:
        raise ValueError("title has no letters or digits that can appear in a slug")
    return "-".join(runs)
