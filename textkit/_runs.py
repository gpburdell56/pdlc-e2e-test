"""Run splitting: the shared rules for reading and fitting a Title's Runs."""

import unicodedata


def split_runs(text: str, lower: bool = False) -> list[str]:
    """Return the Runs of ``text``, in order.

    The text is normalized to Unicode NFC and then, if ``lower`` is true,
    lowercased. A Run is a longest sequence of characters for which
    ``str.isalnum()`` is true; every other character only separates
    Runs. A text with no letters or digits gives an empty list.
    """
    text = unicodedata.normalize("NFC", text)
    if lower:
        text = text.lower()
    return "".join(c if c.isalnum() else " " for c in text).split()


def fit_runs(runs: list[str], joiner: str, limit: int) -> str:
    """Join the leading Runs with ``joiner``, at most ``limit`` characters.

    Runs are added from the first while the result stays within
    ``limit``; the first Run that doesn't fit ends it, so the result
    never ends with a joiner. If the first Run alone is longer than
    ``limit``, the result is its first ``limit`` characters. Callers
    pass at least one Run and a ``limit`` of at least 1.
    """
    result = runs[0][:limit]
    for run in runs[1:]:
        if len(result) + len(joiner) + len(run) > limit:
            break
        result += joiner + run
    return result
