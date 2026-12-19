import re
from collections.abc import Iterable

from textkit._name_cleaner import check_max_length, fit_runs, name_runs

# Names Windows reserves, after casefold(); a File name whose part before the
# extension is one of these counts as taken (002 AC3).
_RESERVED_NAMES = frozenset(
    ["con", "prn", "aux", "nul"]
    + [f"com{i}" for i in range(1, 10)]
    + [f"lpt{i}" for i in range(1, 10)]
)


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str, *, max_length: int | None = 50) -> str:
    """Turn a Title into a Slug: lowercase ASCII letter and digit runs joined by hyphens.

    A Slug longer than max_length (default 50) keeps only the whole Slug parts
    from the start that fit; a first Slug part longer than max_length is cut to
    max_length characters. max_length is keyword-only; None turns the limit off.

    Raises TypeError if title is not a str or max_length is not an int or None
    (bool included), ValueError if max_length is below 1, and ValueError if
    title has no letters or digits that can appear in a slug; that message ends
    with repr() of title as given.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    check_max_length(max_length)
    runs = [run.lower() for run in name_runs(title)]
    if not runs:
        raise ValueError(f"title has no letters or digits that can appear in a slug: {title!r}")
    return fit_runs(runs, "-", max_length)


def safe_filename(
    title: str,
    existing: Iterable[str] = (),
    *,
    extension: str = "",
    max_length: int | None = 50,
) -> str:
    """Turn a Title into a File name that is free among the Existing file names.

    The File name is the Title's runs of ASCII letters and digits, in their own
    case, joined by underscores, then extension as given. If that name matches
    one of existing (compared after casefold()) or is a name Windows reserves
    (CON, PRN, AUX, NUL, COM1-COM9, LPT1-LPT9), the first free of _2, _3, ...
    is added before the extension. The whole File name, suffix and extension
    included, is at most max_length characters (default 50; None for no limit):
    only whole runs that fit are kept, and a first run that is too long is cut.
    existing may be any iterable of str, such as a generator; it is read once.

    Raises TypeError if title is not a str, existing is a str or not iterable
    or holds anything but str, extension is not a str, or max_length is not an
    int or None (bool included). Raises ValueError if extension is not empty
    and not dot-separated ASCII letters and digits (such as ".md" or ".tar.gz"),
    if max_length is below 1, if title has no letters or digits that can appear
    in a file name (the message ends with repr() of title), or if no free File
    name fits in max_length. Arguments are checked before the title's content.
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, not {type(title).__name__}")
    not_iterable = f"existing must be an iterable of str, not {type(existing).__name__}"
    if isinstance(existing, str):
        raise TypeError(not_iterable)
    try:
        names = iter(existing)
    except TypeError:
        raise TypeError(not_iterable) from None
    taken = set()
    for name in names:
        if not isinstance(name, str):
            raise TypeError(f"existing must hold only str, not {type(name).__name__}")
        taken.add(name.casefold())
    if not isinstance(extension, str):
        raise TypeError(f"extension must be a str, not {type(extension).__name__}")
    if not re.fullmatch(r"(\.[A-Za-z0-9]+)*", extension):
        raise ValueError(
            f"extension must be empty or a dot followed by ASCII letters and digits, not {extension!r}"
        )
    check_max_length(max_length)
    runs = name_runs(title)
    if not runs:
        raise ValueError(f"title has no letters or digits that can appear in a file name: {title!r}")
    n = 0
    while True:
        n += 1
        suffix = "" if n == 1 else f"_{n}"
        room = None
        if max_length is not None:
            room = max_length - len(suffix) - len(extension)
            if room < 1:
                raise ValueError(f"no free file name fits in max_length {max_length}")
        name = fit_runs(runs, "_", room) + suffix
        if name.casefold() not in _RESERVED_NAMES and (name + extension).casefold() not in taken:
            return name + extension
