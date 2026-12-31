import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    kept = ""
    for char in title.lower():
        is_mark = unicodedata.category(char).startswith("M")
        kept += char if char.isalpha() or char.isdigit() or is_mark else " "
    return "-".join(kept.split())
