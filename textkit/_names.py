"""Name builder: shared rules for splitting a Text into ASCII parts and
joining them within a length limit. Internal; not exported from textkit."""
import re
import unicodedata


def ascii_parts(text: str) -> list[str]:
    """Return the ASCII parts of text, in order, with their case kept."""
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return [part for part in re.split(r"[^A-Za-z0-9]+", plain) if part]


def join_within(parts: list[str], separator: str, limit: int | None) -> str:
    """Join a non-empty list of parts with separator, cut to fit limit."""
    if limit is None:
        return separator.join(parts)
    joined = parts[0][:limit]
    for part in parts[1:]:
        if len(joined) + len(separator) + len(part) > limit:
            break
        joined += separator + part
    return joined


def check_max_length(max_length: object) -> None:
    """Raise if max_length isn't None or an int of 1 or more (bool excluded).

    Raises TypeError naming the type it got, or ValueError if below 1.
    """
    if max_length is None:
        return
    if type(max_length) is not int:
        raise TypeError(
            f"max_length must be an int or None, not {type(max_length).__name__}"
        )
    if max_length < 1:
        raise ValueError("max_length must be at least 1")
