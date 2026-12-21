import unicodedata

_MAX_SLUG_LENGTH = 50


def _title_groups(text: str) -> list[str]:
    """Return the groups of letters and digits in the Text, each with its marks, in NFC."""
    groups: list[str] = []
    group = ""
    for char in unicodedata.normalize("NFC", text):
        if char.isalnum() or (group and unicodedata.category(char).startswith("M")):
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    return groups


def word_count(text: str) -> int:
    """Return the number of Words in the Text: runs of characters separated by whitespace."""
    return len(text.split())


def slugify(title: str) -> str:
    """Return the Slug of a Title: its groups of letters and digits in lower case, joined by hyphens.

    The Slug is at most 50 characters. A longer one is cut after the last
    whole group that fits; a first group longer than 50 characters is cut
    inside it, keeping each letter or digit with its combining marks.

    Raises ValueError if the Title has no letters or digits.
    """
    text = unicodedata.normalize("NFC", title.lower())
    groups: list[str] = []
    group = ""
    for char in text:
        if char.isalnum() or (group and unicodedata.category(char).startswith("M")):
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    if not groups:
        raise ValueError("No Slug for this Title: it has no letters or digits")
    slug = groups[0]
    if len(slug) > _MAX_SLUG_LENGTH:
        cut = _MAX_SLUG_LENGTH
        while cut > 0 and unicodedata.category(slug[cut]).startswith("M"):
            cut -= 1
        if cut == 0:
            cut = _MAX_SLUG_LENGTH
        return slug[:cut]
    for group in groups[1:]:
        if len(slug) + 1 + len(group) > _MAX_SLUG_LENGTH:
            break
        slug += "-" + group
    return slug
