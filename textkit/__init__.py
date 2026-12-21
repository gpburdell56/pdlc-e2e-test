import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Return the Slug of a Title."""
    text = unicodedata.normalize("NFC", title)
    text = unicodedata.normalize("NFC", text.lower())
    groups: list[str] = []
    group = ""
    for char in text:
        if char.isalnum():
            group += char
        elif group and unicodedata.category(char).startswith("M"):
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    return "-".join(groups)
