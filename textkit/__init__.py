import re
import unicodedata


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str, *, max_length: int | None = 50) -> str:
    """Turn a Title into a Slug: lowercase ASCII letter and digit runs joined by hyphens.

    A Slug longer than max_length (default 50) keeps only the whole Slug parts
    from the start that fit; a first Slug part longer than max_length is cut to
    max_length characters. max_length is keyword-only; None turns the limit off.

    Raises TypeError if title is not a str or max_length is not an int or None
    (bool included), ValueError if max_length is below 1, and ValueError if
    title has no letters or digits that can appear in a slug; that message ends
    with repr() of title as given.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    if max_length is not None:
        if isinstance(max_length, bool) or not isinstance(max_length, int):
            raise TypeError(f"max_length must be an int or None, not {type(max_length).__name__}")
        if max_length < 1:
            raise ValueError(f"max_length must be at least 1, not {max_length}")
    decomposed = unicodedata.normalize("NFKD", title.casefold())
    folded = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    runs = re.findall(r"[a-z0-9]+", folded)
    if not runs:
        raise ValueError(f"title has no letters or digits that can appear in a slug: {title!r}")
    slug = "-".join(runs)
    if max_length is None or len(slug) <= max_length:
        return slug
    kept = runs[0][:max_length]
    for run in runs[1:]:
        if len(kept) + 1 + len(run) > max_length:
            break
        kept += "-" + run
    return kept
