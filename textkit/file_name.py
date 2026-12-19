import re
from collections.abc import Iterable

from textkit._title_folding import join_within, title_words

MAX_FILE_NAME_LENGTH = 50


def safe_file_name(title: str, existing_names: Iterable[str] = (), extension: str = "") -> str:
    """Turn a title into a safe file name."""
    if extension and not re.fullmatch(r"\.?[A-Za-z0-9]+", extension):
        raise ValueError(f"extension must be ASCII letters and digits: {extension!r}")
    name = join_within(title_words(title), "_", MAX_FILE_NAME_LENGTH)
    if extension:
        name += "." + extension.lstrip(".")
    return name
