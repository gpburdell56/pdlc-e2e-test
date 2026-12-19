import re
from collections.abc import Iterable

from ._ascii_parts import ascii_parts, check_max_length, fit_parts

# File name stems Windows reserves for devices, in upper case.
RESERVED_NAMES = frozenset(
    ["CON", "PRN", "AUX", "NUL"]
    + [f"COM{i}" for i in range(1, 10)]
    + [f"LPT{i}" for i in range(1, 10)]
)


def safe_filename(
    title: str,
    existing_names: Iterable[str],
    extension: str = "",
    max_length: int | None = 50,
) -> str:
    """Turn a Title into a File name that isn't one of the Existing names.

    The Title's runs of ASCII letters and digits (accents removed,
    compatibility forms expanded) keep their case and are joined by single
    underscores, then the extension follows: "" for none, or ASCII letters
    and digits with or without one leading dot ("pdf" and ".pdf" both give
    ".pdf"). Existing names are compared without regard to case. A taken
    File name, or one whose stem Windows reserves (CON, PRN, AUX, NUL,
    COM1-COM9, LPT1-LPT9), gets "_N" before the extension, with N the lowest
    free number from 2 up.

    The whole File name, number and extension included, is at most
    max_length characters (50 by default; None for no limit): the stem is
    cut between runs to make room, and a first run that is too long is cut
    at the limit.

    Raises TypeError if title or extension isn't a str, if existing_names is
    a str or bytes, isn't iterable or holds a value that isn't a str, or if
    max_length isn't an int or None (a bool counts as not an int). Raises
    ValueError if the extension is malformed, if max_length is below 1 plus
    the extension's length, if the Title has no letters or digits that can
    make a file name, or if no free file name fits within max_length.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    names_error = TypeError(
        f"existing_names must be an iterable of str, not {type(existing_names).__name__}"
    )
    if isinstance(existing_names, (str, bytes)):
        raise names_error
    try:
        iterator = iter(existing_names)
    except TypeError:
        raise names_error from None
    taken = set()
    for name in iterator:
        if not isinstance(name, str):
            raise TypeError(
                f"existing_names must hold only str, not {type(name).__name__}"
            )
        taken.add(name.lower())
    if not isinstance(extension, str):
        raise TypeError(f"extension must be a str, not {type(extension).__name__}")
    suffix = ""
    if extension != "":
        rest = extension.removeprefix(".")
        if not re.fullmatch(r"[A-Za-z0-9]+", rest):
            raise ValueError(
                f"extension {extension!r} must be ASCII letters and digits, "
                "with or without one leading dot"
            )
        suffix = "." + rest
    check_max_length(max_length, 1 + len(suffix))
    parts = ascii_parts(title)
    if not parts:
        raise ValueError(
            f"title {title!r} has no letters or digits that can make a file name"
        )
    n = 1
    while True:
        number = "" if n == 1 else f"_{n}"
        if max_length is None:
            stem = "_".join(parts)
        else:
            budget = max_length - len(number) - len(suffix)
            if budget < 1:
                raise ValueError(
                    f"no free file name fits within max_length {max_length}"
                )
            stem = fit_parts(parts, "_", budget)
        candidate = stem + number + suffix
        reserved = n == 1 and stem.upper() in RESERVED_NAMES
        if candidate.lower() not in taken and not reserved:
            return candidate
        n += 1
