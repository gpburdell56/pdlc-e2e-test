import unicodedata

_MAX_LENGTH = 50


def slugify(title: str) -> str:
    """Turn a Title into a Slug.

    The Title is normalized to Unicode NFC and lowercased. Its runs of
    letters and digits (characters where ``str.isalnum()`` is true, from
    any script) are joined by single hyphens; every other character only
    separates runs. The Slug is at most 50 characters: Runs are added
    from the first while they fit, so a long Slug ends at the end of a
    Run, with no trailing hyphen. If the first Run alone is longer than
    50 characters, the Slug is its first 50 characters. Length is counted
    in characters after NFC normalization.

    Raises:
        ValueError: if the Title has no letters or digits. The message
            shows the Title as given, before normalizing, as ``repr``
            writes it.
    """
    text = unicodedata.normalize("NFC", title).lower()
    runs = "".join(c if c.isalnum() else " " for c in text).split()
    if not runs:
        raise ValueError(f"title has no letters or digits: {title!r}")
    slug = runs[0][:_MAX_LENGTH]
    for run in runs[1:]:
        if len(slug) + 1 + len(run) > _MAX_LENGTH:
            break
        slug += "-" + run
    return slug
