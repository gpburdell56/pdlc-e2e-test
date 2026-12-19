import re
from collections.abc import Iterable

from ._names import ascii_parts, check_max_length, join_within

RESERVED_NAMES = frozenset(
    ["CON", "PRN", "AUX", "NUL"]
    + [f"COM{i}" for i in range(1, 10)]
    + [f"LPT{i}" for i in range(1, 10)]
)


def safe_filename(
    title: str,
    *,
    extension: str = "",
    existing: Iterable[str] = (),
    max_length: int | None = 100,
) -> str:
    """Turn a Title into a File name that isn't among the Existing names.

    The Title's ASCII parts (accents removed, case kept) are joined by
    underscores and followed by the Extension as given, such as ".pdf".
    If that File name matches an Existing name, ignoring case, or is a
    Windows reserved name (CON, PRN, AUX, NUL, COM1-COM9, LPT1-LPT9), the
    lowest free "_2", "_3", ... is added before the Extension.

    The whole File name is at most max_length characters (100 by default);
    the joined parts are cut on a part boundary to make room for the suffix
    and Extension, which are never cut. Pass max_length=None for no limit.

    Raises TypeError if title or extension isn't a str, if existing is a str
    or bytes, isn't iterable or holds a value that isn't a str, or if
    max_length isn't an int or None (a bool counts as not an int). Raises
    ValueError if the Extension is malformed, the Title has no letters or
    digits that can make a File name, max_length is below 1, or no free File
    name fits within max_length.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    if not isinstance(extension, str):
        raise TypeError(f"extension must be a str, not {type(extension).__name__}")
    if isinstance(existing, (str, bytes)):
        raise TypeError(
            f"existing must be an iterable of str, not {type(existing).__name__}"
        )
    try:
        names = list(existing)
    except TypeError:
        raise TypeError(
            f"existing must be an iterable of str, not {type(existing).__name__}"
        ) from None
    for name in names:
        if not isinstance(name, str):
            raise TypeError(f"existing must hold str values, not {type(name).__name__}")
    check_max_length(max_length)
    if not re.fullmatch(r"(?:\.[A-Za-z0-9]+)*", extension):
        raise ValueError(
            f"extension {extension!r} must be empty or dot-led groups of "
            "ASCII letters and digits, such as '.pdf' or '.tar.gz'"
        )
    parts = ascii_parts(title)
    if not parts:
        raise ValueError(
            f"title {title!r} has no letters or digits that can make a file name"
        )
    taken = {name.casefold() for name in names}
    n = 1
    while True:
        suffix = "" if n == 1 else f"_{n}"
        room = None if max_length is None else max_length - len(suffix) - len(extension)
        if room is not None and room < 1:
            raise ValueError("no free file name fits within max_length")
        stem = join_within(parts, "_", room)
        candidate = stem + suffix + extension
        if (
            candidate.casefold() not in taken
            and (stem + suffix).upper() not in RESERVED_NAMES
        ):
            return candidate
        n += 1
