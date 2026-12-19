from textkit.slug import slugify

__all__ = ["word_count", "slugify"]


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())
