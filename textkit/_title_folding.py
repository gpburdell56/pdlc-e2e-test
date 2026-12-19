"""Title folding: the shared rule behind slugify and safe_file_name (specs/components/title-folding.md)."""

import re
import unicodedata


def title_words(title: str) -> list[str]:
    """Return the Title words of a title: its runs of ASCII letters and digits, in order, case kept.

    Accents are removed from letters first; every other character is a separator.
    Raises ValueError, whose message quotes the title, if the title has no ASCII letters or digits.
    """
    decomposed = unicodedata.normalize("NFD", title)
    unaccented = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    words = re.findall(r"[A-Za-z0-9]+", unaccented)
    if not words:
        raise ValueError(f"title has no ASCII letters or digits: {title!r}")
    return words
