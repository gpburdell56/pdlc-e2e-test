from textkit._runs import fit_runs, split_runs

_MAX_LENGTH = 50


def slugify(title: str) -> str:
    """Turn a Title into a Slug.

    The Title is normalized to Unicode NFC and lowercased. Its runs of
    letters and digits (characters where ``str.isalnum()`` is true, from
    any script) are joined by single hyphens; every other character only
    separates runs. The Slug is at most 50 characters: Runs are added
    from the first while they fit, so a long Slug ends at the end of a
    Run, with no trailing hyphen. If the first Run alone is longer than
    50 characters, the Slug is its first 50 characters. Length is counted
    in characters after NFC normalization.

    Raises:
        ValueError: if the Title has no letters or digits. The message
            shows the Title as given, before normalizing, as ``repr``
            writes it.
    """
    runs = split_runs(title, lower=True)
    if not runs:
        raise ValueError(f"title has no letters or digits: {title!r}")
    return fit_runs(runs, "-", _MAX_LENGTH)
