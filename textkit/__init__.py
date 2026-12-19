from textkit.file_name import safe_file_name
from textkit.slug import slugify

__all__ = ["word_count", "slugify", "safe_file_name"]


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())
