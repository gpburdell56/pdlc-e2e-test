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
