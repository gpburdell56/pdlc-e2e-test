"""ASCII parts: shared rules that turn a Text into runs of ASCII letters and
digits, and cut those runs to fit a length limit. Private to textkit."""

import re
import unicodedata


def ascii_parts(text: str) -> list[str]:
    """Return the runs of ASCII letters and digits in text, in order, case kept.

    Each character is first replaced by its Plain ASCII form (compatibility
    decomposition, accent marks removed). Every other character, including
    apostrophes and characters with no Plain ASCII form, separates runs.
    Returns [] when there are none.
    """
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return [part for part in re.split(r"[^A-Za-z0-9]+", plain) if part]


def fit_parts(parts: list[str], separator: str, max_length: int | None) -> str:
    """Join parts with separator, cut between parts to fit max_length.

    Returns the whole join when it fits or max_length is None; otherwise as
    many leading parts as fit. If the first part alone is too long, returns
    its first max_length characters. parts must not be empty, and
    max_length must be None or at least 1.
    """
    joined = separator.join(parts)
    if max_length is None or len(joined) <= max_length:
        return joined
    kept = parts[0][:max_length]
    for part in parts[1:]:
        if len(kept) + len(separator) + len(part) > max_length:
            break
        kept += separator + part
    return kept


def check_max_length(max_length: object, minimum: int) -> None:
    """Check a max_length limit; return None if it is good.

    Raises TypeError if max_length isn't an int or None (a bool counts as
    not an int). Raises ValueError if it is an int below minimum.
    """
    if max_length is None:
        return
    if type(max_length) is not int:
        raise TypeError(
            f"max_length must be an int or None, not {type(max_length).__name__}"
        )
    if max_length < minimum:
        raise ValueError(f"max_length must be at least {minimum}")
