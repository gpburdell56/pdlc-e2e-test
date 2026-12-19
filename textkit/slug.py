from ._ascii_parts import ascii_parts, check_max_length, fit_parts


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
    check_max_length(max_length, 1)
    parts = [part.lower() for part in ascii_parts(title)]
    if not parts:
        raise ValueError(f"title {title!r} has no letters or digits that can make a slug")
    return fit_parts(parts, "-", max_length)
