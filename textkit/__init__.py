import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    text = title.replace("'", "").replace("\u2019", "")
    # Lower first: some letter and accent pairs are one character only in lower case.
    text = unicodedata.normalize("NFC", text.lower())
    kept = ""
    in_letter = False
    for char in text:
        # A combining mark belongs to the letter before it, if there is one.
        if not unicodedata.category(char).startswith("M"):
            in_letter = char.isalpha()
        kept += char if in_letter or char.isdigit() else " "
    slug = "-".join(kept.split())
    if not slug:
        raise ValueError("title has no letters or digits")
    return slug
