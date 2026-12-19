import re
import unicodedata


def slugify(title: str) -> str:
    """Turn a Title into a Slug.

    Characters are replaced by their plain ASCII form (accents removed,
    compatibility forms such as "ﬁ" expanded). The ASCII letters and digits
    are lowercased; every run of other characters becomes a single hyphen,
    with none at the start or end.

    Raises TypeError if title isn't a str, and ValueError if it holds no
    letters or digits that can make a Slug.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    decomposed = unicodedata.normalize("NFKD", title)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    parts = re.split(r"[^a-z0-9]+", plain.lower())
    slug = "-".join(part for part in parts if part)
    if not slug:
        raise ValueError("title has no letters or digits that can make a slug")
    return slug
