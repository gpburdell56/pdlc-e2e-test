def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Return the Slug of a Title."""
    groups: list[str] = []
    group = ""
    for char in title.lower():
        if char.isalnum():
            group += char
        elif group:
            groups.append(group)
            group = ""
    if group:
        groups.append(group)
    return "-".join(groups)
