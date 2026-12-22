import os
import unicodedata
from pathlib import Path

from textkit.title_joiner import join_title

MAX_SLUG_LENGTH = 50
MAX_FILE_NAME_LENGTH = 50
# The names Windows keeps for devices, in the form _comparable gives.
RESERVED_NAMES = {"con", "prn", "aux", "nul"} | {
    port + digit for port in ("com", "lpt") for digit in "123456789¹²³"
}


def word_count(text: str) -> int:
    """Count the Words in a Text, leaving out Dashes that stand on their own."""
    return sum(
        any(unicodedata.category(char) != "Pd" for char in run) for run in text.split()
    )


def slugify(title: str) -> str:
    """Turn a Title into a Slug for a web address."""
    # Lower case can change the length, so it comes before the limit.
    slug = join_title(title.lower(), "-", MAX_SLUG_LENGTH)
    if not slug:
        raise ValueError(
            "No Slug for this Title: it has no letters or digits"
            f" (number of characters: {len(title)})"
        )
    # In the web app, /pages/new opens the form for creating a page.
    if slug == "new":
        return "new-page"
    return slug


def file_name(title: str, folder: Path) -> str:
    """Turn a Title into a File Name that is not taken in the folder."""
    name = join_title(title, "_", MAX_FILE_NAME_LENGTH)
    if not name:
        raise ValueError("No File Name for this Title: it has no letters or digits")
    in_folder = {_comparable(entry.split(".")[0]) for entry in os.listdir(folder)}
    taken = in_folder | RESERVED_NAMES
    candidate = name
    number = 2
    while _comparable(candidate) in taken:
        candidate = f"{name}_{number}"
        number += 1
    return candidate


def _comparable(name: str) -> str:
    """Give names that count as the same one form."""
    # casefold() can turn a mark into a letter, so the marks are put in order first.
    return unicodedata.normalize("NFD", name).casefold()
