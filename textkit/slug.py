import re
import unicodedata

MAX_SLUG_LENGTH = 50


def slugify(title: str) -> str:
    """Turn a title into a URL slug: lowercase ASCII letters and digits joined by single hyphens.

    Accents are removed from letters; every other character is a separator.
    The slug is at most 50 characters (MAX_SLUG_LENGTH): a longer one is cut after
    its last whole word that fits, or at 50 characters if its first word is longer.
    Raises ValueError, whose message quotes the title, if the title has no ASCII letters or digits.
    """
    decomposed = unicodedata.normalize("NFD", title)
    unaccented = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    slug = re.sub(r"[^a-z0-9]+", "-", unaccented.lower()).strip("-")
    if not slug:
        raise ValueError(f"title has no ASCII letters or digits: {title!r}")
    if len(slug) > MAX_SLUG_LENGTH:
        head = slug[: MAX_SLUG_LENGTH + 1]
        cut = head.rfind("-")
        slug = head[:cut] if cut != -1 else slug[:MAX_SLUG_LENGTH]
    return slug
