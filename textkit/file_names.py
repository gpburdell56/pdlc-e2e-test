import unicodedata
from collections.abc import Iterable

from textkit._runs import fit_runs, split_runs

_MAX_LENGTH = 50


def _match_key(name: str) -> str:
    return unicodedata.normalize("NFC", name).casefold()


def file_name(
    title: str, existing: Iterable[str] = (), extension: str = ""
) -> str:
    """Turn a Title into a File name.

    The Title's Runs (as Run splitting reads them, after Unicode NFC
    normalization) keep their letter case and are joined by single
    underscores, keeping the leading Runs that fit in 50 characters (the
    first Run alone is cut to 50 if it is longer). The extension, if
    given, is added at the end as given and doesn't count toward the 50.

    If the name matches one of the Existing names, ``_N`` is added before
    the extension, with the smallest N from 2 that matches none; the Runs
    are then fitted to ``50 - len("_N")`` so the part before the extension
    stays within 50. Two names match when they are equal after Unicode
    NFC normalization and ``str.casefold()``.

    Raises:
        ValueError: if the extension is not empty and not a ``.``
            followed by one or more letters or digits. The message shows
            the extension as ``repr`` writes it.
        ValueError: if the Title has no letters or digits. The message
            shows the Title as given, as ``repr`` writes it.
    """
    if extension and not (
        len(extension) >= 2 and extension[0] == "." and extension[1:].isalnum()
    ):
        raise ValueError(f"extension is not valid: {extension!r}")
    runs = split_runs(title)
    if not runs:
        raise ValueError(f"title has no letters or digits: {title!r}")
    taken = {_match_key(name) for name in existing}
    name = fit_runs(runs, "_", _MAX_LENGTH) + extension
    n = 2
    while _match_key(name) in taken:
        suffix = f"_{n}"
        name = fit_runs(runs, "_", _MAX_LENGTH - len(suffix)) + suffix + extension
        n += 1
    return name
