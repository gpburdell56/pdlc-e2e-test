def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    kept = ""
    for char in title.lower():
        kept += char if char.isascii() and char.isalnum() else " "
    return "-".join(kept.split())
