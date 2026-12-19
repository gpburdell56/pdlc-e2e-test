import re
from collections.abc import Iterable

from ._parts import check_limit, join_parts, title_parts

RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def safe_filename(
    title: str,
    *,
    taken: Iterable[str] = (),
    extension: str = "",
    max_length: int | None = 50,
) -> str:
    """Turn a Title into a File name that matches none of the taken names.

    The Title's characters are replaced by their plain ASCII form; its runs
    of ASCII letters and digits keep their letter case and are joined by
    single underscores. extension ("" or a "." followed by letters and
    digits, such as ".pdf" or ".tar.gz") is added exactly as given.

    If the name matches a name in taken (letter case ignored, extension
    included) or is a Windows device name such as CON or NUL, "_2", "_3",
    ... is added before the extension, using the first free number.

    The whole File name, number and extension included, is at most
    max_length characters (50 by default; None for no limit). The Title's
    parts are cut on a part boundary to make room.

    Raises TypeError if title, extension or an item of taken isn't a str,
    if taken isn't iterable or is a single str or bytes, or if max_length
    isn't an int or None. Raises ValueError if extension isn't valid, if
    title has no letters or digits, if max_length is below 1, or if
    max_length leaves no room for the title.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    if not isinstance(extension, str):
        raise TypeError(f"extension must be a str, not {type(extension).__name__}")
    if isinstance(taken, (str, bytes)):
        raise TypeError(
            f"taken must be an iterable of str, not a single {type(taken).__name__}"
        )
    try:
        names = iter(taken)
    except TypeError:
        raise TypeError(
            f"taken must be an iterable of str, not {type(taken).__name__}"
        ) from None
    taken_folded = set()
    for name in names:
        if not isinstance(name, str):
            raise TypeError(f"taken must hold only str, not {type(name).__name__}")
        taken_folded.add(name.casefold())
    check_limit(max_length)
    if extension and not re.fullmatch(r"(\.[A-Za-z0-9]+)+", extension):
        raise ValueError(
            f"extension must be empty or a '.' followed by letters and digits, "
            f"not {extension!r}"
        )
    parts = title_parts(title)
    if not parts:
        raise ValueError(
            f"title {title!r} has no letters or digits that can make a file name"
        )
    n = 1
    while True:
        number = "" if n == 1 else f"_{n}"
        room = None if max_length is None else max_length - len(number) - len(extension)
        if room is not None and room < 1:
            raise ValueError(
                f"max_length is too small for the extension and number: "
                f"{max_length} leaves no room for the title"
            )
        stem = join_parts(parts, "_", room) + number
        name = stem + extension
        if name.casefold() not in taken_folded and stem.upper() not in RESERVED:
            return name
        n += 1
