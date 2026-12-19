import unicodedata


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    text = unicodedata.normalize("NFC", title).lower()
    runs = "".join(c if c.isalnum() else " " for c in text).split()
    if not runs:
        raise ValueError("title has no letters or digits")
    return "-".join(runs)
