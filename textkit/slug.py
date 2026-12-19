import re
import unicodedata


def slugify(title: str) -> str:
    """Turn a title into a URL slug: lowercase ASCII letters and digits joined by single hyphens.

    Accents are removed from letters; every other character is a separator.
    Raises ValueError if the title has no ASCII letters or digits.
    """
    decomposed = unicodedata.normalize("NFD", title)
    unaccented = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", unaccented.lower()).strip("-")
    if not slug:
        raise ValueError("title has no ASCII letters or digits")
    return slug
