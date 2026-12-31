import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    kept = ""
    in_letter = False
    for char in title.lower():
        # A combining mark belongs to the letter before it, if there is one.
        if not unicodedata.category(char).startswith("M"):
            in_letter = char.isalpha()
        kept += char if in_letter or char.isdigit() else " "
    return "-".join(kept.split())
