import unicodedata

_MAX_SLUG_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Return the Slug of a Title: its groups of letters and digits in lower case, joined by hyphens.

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
        raise ValueError("the Title has no letters or digits")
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
