from collections.abc import Iterable

from textkit._title_folding import join_within, title_words

MAX_FILE_NAME_LENGTH = 50


def safe_file_name(title: str, existing_names: Iterable[str] = (), extension: str = "") -> str:
    """Turn a title into a safe file name."""
    return join_within(title_words(title), "_", MAX_FILE_NAME_LENGTH)
