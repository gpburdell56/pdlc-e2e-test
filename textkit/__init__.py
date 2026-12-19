from .filename import safe_filename
from .slug import slugify


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())
