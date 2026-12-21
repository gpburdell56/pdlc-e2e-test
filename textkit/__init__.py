import unicodedata
from collections.abc import Collection

MAX_SLUG_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def _title_groups(title: str) -> list[str]:
    """Split a Title into its Groups (component Title groups).

    The Title is put in NFC form. A Group is a longest run of letters and
    digits, from any script, with its case kept and with the accent marks
    that follow a letter or digit in it. Every other character separates
    Groups. A Title with no letters or digits gives an empty list.
    """
    groups = []
    group = ""
    for char in unicodedata.normalize("NFC", title):
        if char.isalnum() or (group and unicodedata.category(char).startswith("M")):
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    return groups


def slugify(title: str) -> str:
    """Turn a Title into its Slug.

    The Slug is the Title's letters and digits, from any script, in
    lowercase, with any accent marks kept on the letter or digit before
    them. Each run of other characters becomes one hyphen, and there is no
    hyphen at the start or end.

    The Slug is at most 50 characters long, counted as len() counts them.
    A longer one keeps only its leading whole groups. If the first group
    alone is longer than 50 characters, the Slug is its longest start
    within 50 characters that keeps each letter or digit with its marks.

    Raises ValueError if the Title has no letters or digits.
    """
    runs = [group.lower() for group in _title_groups(title)]
    if not runs:
        raise ValueError("No Slug for this Title: it has no letters or digits")
    slug = runs[0]
    if len(slug) > MAX_SLUG_LENGTH:
        end = MAX_SLUG_LENGTH
        while unicodedata.category(slug[end]).startswith("M"):
            end -= 1
        return slug[:end]
    for group in runs[1:]:
        if len(slug) + 1 + len(group) > MAX_SLUG_LENGTH:
            break
        slug += "-" + group
    return slug


def file_name(title: str, existing: Collection[str]) -> str:
    """Turn a Title into a File name unlike any name in ``existing``.

    The File name is the Title's Groups, with their case and accent marks
    kept, joined by single underscores. If that name matches one in
    ``existing``, it gets ``_2``, ``_3`` or the smallest number from 2 up
    that matches none. Two names match when they are equal after NFC
    normalisation with their case ignored. ``existing`` is not changed.

    Raises ValueError if the Title has no letters or digits.
    """
    groups = _title_groups(title)
    if not groups:
        raise ValueError("No File name for this Title: it has no letters or digits")
    name = "_".join(groups)
    taken = {_match_key(other) for other in existing}
    candidate = name
    number = 2
    while _match_key(candidate) in taken:
        candidate = f"{name}_{number}"
        number += 1
    return candidate


def _match_key(name: str) -> str:
    """Return the form in which two names are compared for a File name."""
    return unicodedata.normalize("NFC", name).casefold()
