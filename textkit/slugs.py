import unicodedata


def slugify(title: str) -> str:
    """Turn a Title into a Slug.

    The Title is normalized to Unicode NFC and lowercased. Its runs of
    letters and digits (characters where ``str.isalnum()`` is true, from
    any script) are joined by single hyphens; every other character only
    separates runs. There is no length limit.

    Raises:
        ValueError: if the Title has no letters or digits.
    """
    text = unicodedata.normalize("NFC", title).lower()
    runs = "".join(c if c.isalnum() else " " for c in text).split()
    if not runs:
        raise ValueError("title has no letters or digits")
    return "-".join(runs)
