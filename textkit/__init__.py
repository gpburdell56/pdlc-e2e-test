import re
import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str, *, max_length: int | None = None) -> str:
    """Turn a Title into a Slug of lowercase ASCII letters and digits joined by hyphens.

    Accented letters are folded to ASCII, apostrophes are dropped and other
    non-ASCII characters are left out. Raises ValueError if nothing is left;
    its message includes the Title as given, shown with repr().

    If max_length is given, the Slug has at most that many characters: it keeps
    the leading whole groups that fit, and if the first group alone is too long,
    its first max_length characters. Without max_length the Slug is not capped.
    Raises ValueError if max_length is below 1.
    """
    if max_length is not None and max_length < 1:
        raise ValueError("max_length must be 1 or more")
    folded = unicodedata.normalize("NFKD", title.replace("'", ""))
    ascii_title = folded.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")
    if not slug:
        raise ValueError(
            f"Title has no ASCII letters or digits to make a slug from: {title!r}"
        )
    if max_length is not None and len(slug) > max_length:
        head = slug[: max_length + 1]
        if "-" in head:
            slug = head.rsplit("-", 1)[0]
        else:
            slug = head[:max_length]
    return slug
