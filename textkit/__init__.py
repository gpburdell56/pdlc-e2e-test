import re
import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug of lowercase ASCII letters and digits joined by hyphens.

    Accented letters are folded to ASCII, apostrophes are dropped and other
    non-ASCII characters are left out. Raises ValueError if nothing is left.
    """
    folded = unicodedata.normalize("NFKD", title.replace("'", ""))
    ascii_title = folded.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")
    if not slug:
        raise ValueError("Title has no ASCII letters or digits to make a slug from")
    return slug
