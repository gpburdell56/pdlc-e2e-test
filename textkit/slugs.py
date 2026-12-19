def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    runs = "".join(c if c.isalnum() else " " for c in title.lower()).split()
    return "-".join(runs)
