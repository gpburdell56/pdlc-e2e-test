import re
from collections.abc import Iterable
from itertools import chain, count

from textkit._title_folding import join_within, title_words

MAX_FILE_NAME_LENGTH = 50


def safe_file_name(title: str, existing_names: Iterable[str] = (), extension: str = "") -> str:
    """Turn a title into a file name that is safe on common file systems and not already taken.

    The name is the title's ASCII letters and digits, case kept, joined by underscores;
    accents are removed from letters and every other character is a separator. It is at
    most 50 characters (MAX_FILE_NAME_LENGTH) before the extension, cut after a whole word.
    If it matches one of existing_names, ignoring case, the lowest free suffix _2, _3, ...
    goes before the extension, still within the 50 characters. extension is ASCII letters
    and digits with or without one leading dot; the result keeps its case.
    Raises ValueError, whose message quotes the value, if the title has no ASCII letters or
    digits or the extension is not ASCII letters and digits.
    """
    if extension and not re.fullmatch(r"\.?[A-Za-z0-9]+", extension):
        raise ValueError(f"extension must be ASCII letters and digits: {extension!r}")
    words = title_words(title)
    ending = "." + extension.lstrip(".") if extension else ""
    taken = {name.casefold() for name in existing_names}
    for suffix in chain([""], (f"_{n}" for n in count(2))):
        base = join_within(words, "_", MAX_FILE_NAME_LENGTH - len(suffix))
        candidate = base + suffix + ending
        if candidate.casefold() not in taken:
            return candidate
