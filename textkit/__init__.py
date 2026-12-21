import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Return the Slug of a Title: its groups of letters and digits in lower case, joined by hyphens.

    Raises ValueError if the Title has no letters or digits.
    """
    text = unicodedata.normalize("NFC", title)
    text = unicodedata.normalize("NFC", text.lower())
    groups: list[str] = []
    group = ""
    for char in text:
        if char.isalnum() or (group and unicodedata.category(char).startswith("M")):
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    if not groups:
        raise ValueError("the Title has no letters or digits")
    return "-".join(groups)
