import unicodedata

MAX_SLUG_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug for a web address."""
    slug = ""
    after_kept = False
    for char in unicodedata.normalize("NFC", title.lower()):
        # isalnum() rejects combining marks, such as Hindi vowel signs.
        is_mark = unicodedata.category(char).startswith("M")
        keep = char.isalnum() or (is_mark and after_kept)
        if keep:
            if slug and not after_kept:
                slug += "-"
            slug += char
        after_kept = keep
    if not slug:
        raise ValueError("No Slug for this Title: it has no letters or digits")
    if len(slug) > MAX_SLUG_LENGTH:
        # One place past the limit: a hyphen there leaves a full-length Slug.
        cut = slug.rfind("-", 0, MAX_SLUG_LENGTH + 1)
        slug = slug[:cut] if cut != -1 else slug[:MAX_SLUG_LENGTH]
    return slug
