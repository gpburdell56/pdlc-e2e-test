def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    runs = "".join(c if c.isalnum() else " " for c in title.lower()).split()
    if not runs:
        raise ValueError("title has no letters or digits")
    return "-".join(runs)
