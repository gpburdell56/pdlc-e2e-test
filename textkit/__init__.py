from textkit.title_joiner import join_title

MAX_SLUG_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug for a web address."""
    # Lower case can change the length, so it comes before the limit.
    slug = join_title(title.lower(), "-", MAX_SLUG_LENGTH)
    if not slug:
        raise ValueError("No Slug for this Title: it has no letters or digits")
    return slug
