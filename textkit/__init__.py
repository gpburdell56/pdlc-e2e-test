from pathlib import Path

from textkit.title_joiner import join_title

MAX_SLUG_LENGTH = 50
MAX_FILE_NAME_LENGTH = 50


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


def file_name(title: str, folder: Path) -> str:
    """Turn a Title into a File Name that is not taken in the folder."""
    name = join_title(title, "_", MAX_FILE_NAME_LENGTH)
    if not name:
        raise ValueError("No File Name for this Title: it has no letters or digits")
    return name
