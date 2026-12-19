"""Title splitting: shared, private steps for slugify and safe_filename."""
import re
import unicodedata


def title_parts(title: str) -> list[str]:
    """Return the Title parts of title, in order, letter case kept.

    Each character is replaced by its plain ASCII form; every other
    character that isn't an ASCII letter or digit separates Title parts.
    The list is empty when the Title has no Title parts.
    """
    decomposed = unicodedata.normalize("NFKD", title)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return [part for part in re.split(r"[^A-Za-z0-9]+", plain) if part]


def join_parts(parts: list[str], separator: str, limit: int | None) -> str:
    """Join a non-empty list of Title parts with separator, within limit.

    With limit None, or when everything fits, all parts are joined.
    Otherwise as many leading parts as fit are kept; a first part longer
    than the limit is cut to its first limit characters.
    """
    joined = separator.join(parts)
    if limit is None or len(joined) <= limit:
        return joined
    kept = parts[0][:limit]
    for part in parts[1:]:
        if len(kept) + len(separator) + len(part) > limit:
            break
        kept += separator + part
    return kept


def check_limit(max_length: object) -> None:
    """Raise if max_length isn't None or an int of 1 or more.

    Raises TypeError if max_length isn't an int or None (a bool counts as
    not an int), and ValueError if it is an int below 1.
    """
    if max_length is None:
        return
    if type(max_length) is not int:
        raise TypeError(
            f"max_length must be an int or None, not {type(max_length).__name__}"
        )
    if max_length < 1:
        raise ValueError("max_length must be at least 1")
