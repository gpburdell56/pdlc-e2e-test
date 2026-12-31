import unicodedata

_MAX_SLUG_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    text = title.replace("'", "").replace("\u2019", "")
    # Lower first: some letter and accent pairs are one character only in lower case.
    text = unicodedata.normalize("NFC", text.lower())
    slug = ""
    for word in text.split():
        part = _slug_part(word)
        if not part:
            continue
        longer_slug = f"{slug}-{part}" if slug else part
        if len(longer_slug) > _MAX_SLUG_LENGTH:
            if not slug:
                raise ValueError(
                    "title's first word is too long: "
                    f"a slug has at most {_MAX_SLUG_LENGTH} characters"
                )
            break
        slug = longer_slug
    if not slug:
        raise ValueError("No Slug for this Title: it has no letters or digits")
    return slug


def _slug_part(word: str) -> str:
    """Turn one Word into its part of a Slug, empty if it has no letters or digits."""
    kept = ""
    in_letter = False
    for char in word:
        # A combining mark belongs to the letter before it, if there is one.
        if not unicodedata.category(char).startswith("M"):
            in_letter = char.isalpha()
        kept += char if in_letter or char.isdigit() else " "
    return "-".join(kept.split())
