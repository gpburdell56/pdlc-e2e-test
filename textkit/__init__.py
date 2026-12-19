import re
import unicodedata
from collections.abc import Iterable

_DEVICE_NAMES = frozenset(
    ["CON", "PRN", "AUX", "NUL"]
    + [f"COM{digit}" for digit in range(1, 10)]
    + [f"LPT{digit}" for digit in range(1, 10)]
)


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def _title_groups(title: str) -> list[str]:
    """Split a Title into its Groups, letter case kept (Title groups G1–G3).

    Apostrophes are dropped, accented letters are folded to ASCII and other
    non-ASCII characters are left out. Returns an empty list if no Group is left.
    """
    without_apostrophes = title.replace("'", "").replace("’", "")
    folded = unicodedata.normalize("NFKD", without_apostrophes)
    ascii_title = folded.encode("ascii", "ignore").decode("ascii")
    return re.findall(r"[A-Za-z0-9]+", ascii_title)


def _fit_groups(groups: list[str], separator: str, limit: int) -> str:
    """Join Groups with separator, shortened to at most limit characters (G4, G5).

    Keeps the leading whole Groups that fit; if the first Group alone is too
    long, returns its first limit characters.
    """
    joined = separator.join(groups)
    if len(joined) <= limit:
        return joined
    head = joined[: limit + 1]
    if separator in head:
        return head.rsplit(separator, 1)[0]
    return head[:limit]


def slugify(title: str, *, max_length: int | None = None) -> str:
    """Turn a Title into a Slug of lowercase ASCII letters and digits joined by hyphens.

    Accented letters are folded to ASCII, apostrophes are dropped and other
    non-ASCII characters are left out. Raises ValueError if nothing is left;
    its message includes the Title as given, shown with repr().

    If max_length is given, the Slug has at most that many characters: it keeps
    the leading whole groups that fit, and if the first group alone is too long,
    its first max_length characters. Without max_length the Slug is not capped.
    Raises ValueError if max_length is below 1.
    """
    if max_length is not None and max_length < 1:
        raise ValueError("max_length must be 1 or more")
    groups = [group.lower() for group in _title_groups(title)]
    if not groups:
        raise ValueError(
            f"Title has no ASCII letters or digits to make a slug from: {title!r}"
        )
    if max_length is None:
        return "-".join(groups)
    return _fit_groups(groups, "-", max_length)


def safe_filename(
    title: str,
    *,
    existing: Iterable[str] = (),
    extension: str = "",
    max_length: int | None = None,
) -> str:
    """Turn a Title into a File name that is safe and not one of the Existing names.

    The Title's Groups keep their letter case and are joined by underscores,
    then the extension (empty, or like ".md" or ".tar.gz") is added as given:
    safe_filename("Café Menu: 2026!", extension=".md") gives "Cafe_Menu_2026.md".

    A name that matches one of the Existing names, ignoring letter case, or is
    a Windows device name such as CON counts as taken; then "_N" is added before
    the extension, with N the smallest free number from 2. Existing names may
    be any iterable of str and are read once.

    If max_length is given, the whole File name has at most that many
    characters: the Groups are shortened at whole Groups to leave room for the
    extension and any "_N". Without max_length the name is not capped.

    Raises ValueError if max_length is below 1, if the extension isn't safe, if
    the Title has no ASCII letters or digits (its message shows the Title with
    repr()), or if no free File name fits in max_length.
    """
    if max_length is not None and max_length < 1:
        raise ValueError("max_length must be 1 or more")
    if not re.fullmatch(r"(\.[A-Za-z0-9]+)*", extension):
        raise ValueError(f"extension must be empty or like '.md': {extension!r}")
    groups = _title_groups(title)
    if not groups:
        raise ValueError(
            f"Title has no ASCII letters or digits to make a file name from: {title!r}"
        )
    taken = {name.lower() for name in existing}
    number = 1
    while True:
        suffix = "" if number == 1 else f"_{number}"
        if max_length is None:
            stem = "_".join(groups)
        else:
            room = max_length - len(extension) - len(suffix)
            if room < 1:
                raise ValueError(f"no free file name fits in max_length: {max_length}")
            stem = _fit_groups(groups, "_", room)
        base = stem + suffix
        candidate = base + extension
        if candidate.lower() not in taken and base.upper() not in _DEVICE_NAMES:
            return candidate
        number += 1
