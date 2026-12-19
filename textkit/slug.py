import re
import unicodedata


def slugify(title: str, max_length: int | None = 50) -> str:
    """Turn a Title into a Slug.

    Characters are replaced by their plain ASCII form (accents removed,
    compatibility forms such as "ﬁ" expanded). The ASCII letters and digits
    are lowercased; every run of other characters becomes a single hyphen,
    with none at the start or end.

    A Slug longer than max_length (50 by default) is cut to as many leading
    Slug parts as fit; if the first Slug part alone is too long, it is cut
    to its first max_length characters. Pass max_length=None for no limit.

    Raises TypeError if title isn't a str, or if max_length isn't an int or
    None (a bool counts as not an int). Raises ValueError if title holds no
    letters or digits that can make a Slug, or if max_length is below 1.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    if max_length is not None:
        if type(max_length) is not int:
            raise TypeError(
                f"max_length must be an int or None, not {type(max_length).__name__}"
            )
        if max_length < 1:
            raise ValueError("max_length must be at least 1")
    decomposed = unicodedata.normalize("NFKD", title)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    parts = [part for part in re.split(r"[^a-z0-9]+", plain.lower()) if part]
    slug = "-".join(parts)
    if not slug:
        raise ValueError(f"title {title!r} has no letters or digits that can make a slug")
    if max_length is not None and len(slug) > max_length:
        kept = parts[0][:max_length]
        for part in parts[1:]:
            if len(kept) + 1 + len(part) > max_length:
                break
            kept += "-" + part
        slug = kept
    return slug
