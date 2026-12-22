def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug for a web address."""
    kept = "".join(char if char.isalnum() else " " for char in title.lower())
    return "-".join(kept.split())
