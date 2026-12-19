"""Name cleaner: shared rules for turning a Text into runs of ASCII letters and digits.

Private helpers used by slugify and safe_filename; not part of the public API.
See specs/components/name-cleaner.md.
"""

import re
import unicodedata


def _fold(ch: str) -> str:
    """Fold one character to lowercase ASCII letters and digits, spaces for the rest, in ch's case."""
    decomposed = unicodedata.normalize("NFKD", ch.casefold())
    kept = "".join(c for c in decomposed if not unicodedata.combining(c))
    folded = re.sub(r"[^a-z0-9]", " ", kept)
    return folded.upper() if ch.isupper() else folded


def name_runs(text: str) -> list[str]:
    """Return the runs of ASCII letters and digits in text, in order, keeping case.

    Letters and digits with an ASCII equivalent become that ASCII in the same
    case; every other character only separates runs.
    """
    return re.findall(r"[A-Za-z0-9]+", "".join(_fold(ch) for ch in text))


def fit_runs(runs: list[str], separator: str, max_length: int | None) -> str:
    """Join as many whole runs from the start as fit in max_length with separator.

    With max_length None, or when all runs fit, all runs are joined. A first
    run longer than max_length is cut to its first max_length characters.
    """
    joined = separator.join(runs)
    if max_length is None or len(joined) <= max_length:
        return joined
    kept = runs[0][:max_length]
    for run in runs[1:]:
        if len(kept) + len(separator) + len(run) > max_length:
            break
        kept += separator + run
    return kept


def check_max_length(max_length: object) -> None:
    """Raise unless max_length is None or an int of at least 1 (bool is rejected).

    Raises TypeError for a value that is not None or an int (bool included) and
    ValueError for an int below 1.
    """
    if max_length is None:
        return
    if isinstance(max_length, bool) or not isinstance(max_length, int):
        raise TypeError(f"max_length must be an int or None, not {type(max_length).__name__}")
    if max_length < 1:
        raise ValueError(f"max_length must be at least 1, not {max_length}")
