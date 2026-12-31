import unicodedata
from collections.abc import Iterable

_MAX_CLEAN_LENGTH = 50

# The names Windows reserves for devices, as _name_key gives them.
_RESERVED_NAME_KEYS = {"con", "prn", "aux", "nul"} | {
    device + digit for device in ("com", "lpt") for digit in "123456789\u00b9\u00b2\u00b3"
}


def word_count(text: str) -> int:
    """Count the Words in a text, except those made only of dashes."""
    return sum(not _is_only_dashes(word) for word in text.split())


def _is_only_dashes(word: str) -> bool:
    """Say whether every character of a Word is a dash."""
    return all(unicodedata.category(char) == "Pd" for char in word)


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    try:
        # Lower first: some letter and accent pairs are one character only in lower case.
        slug = _clean_text(title.lower(), "-")
    except _NoLettersOrDigits:
        raise ValueError(
            "No Slug for this Title: it has no letters or digits "
            f"(length in characters: {len(title)})"
        ) from None
    except _FirstWordTooLong:
        raise ValueError(
            "title's first word is too long: "
            f"a slug has at most {_MAX_CLEAN_LENGTH} characters"
        ) from None
    # In the web app, /pages/new opens the form for creating a page.
    return "new-page" if slug == "new" else slug


def file_name(title: str, existing_names: Iterable[str]) -> str:
    """Turn a Document Title into a File Name that is not among the existing names."""
    try:
        name = _clean_text(title, "_")
    except _NoLettersOrDigits:
        raise ValueError("document title has no letters or digits") from None
    except _FirstWordTooLong:
        raise ValueError(
            "document title's first word is too long: a file name has "
            f"at most {_MAX_CLEAN_LENGTH} characters before any number"
        ) from None
    ruled_out = {_name_key(existing.split(".", 1)[0]) for existing in existing_names}
    ruled_out |= _RESERVED_NAME_KEYS
    free_name = name
    number = 2
    while _name_key(free_name) in ruled_out:
        free_name = f"{name}_{number}"
        number += 1
    return free_name


def _name_key(name: str) -> str:
    """Give names that differ only in letter case or stored form the same key."""
    # Normalise again: casefold can leave accents in another order or form.
    folded = unicodedata.normalize("NFD", name).casefold()
    return unicodedata.normalize("NFD", folded)


class _NoLettersOrDigits(ValueError):
    """The Text Cleaner refuses a text with no letters or digits."""


class _FirstWordTooLong(ValueError):
    """The Text Cleaner refuses a text whose first Word is too long."""


def _clean_text(text: str, separator: str) -> str:
    """Turn a text into its first Words, with one separator between the parts."""
    text = text.replace("'", "").replace("\u2019", "")
    text = unicodedata.normalize("NFC", text)
    result = ""
    for word in text.split():
        part = _clean_word(word, separator)
        if not part:
            continue
        longer_result = f"{result}{separator}{part}" if result else part
        if len(longer_result) > _MAX_CLEAN_LENGTH:
            if not result:
                raise _FirstWordTooLong
            break
        result = longer_result
    if not result:
        raise _NoLettersOrDigits
    return result


def _clean_word(word: str, separator: str) -> str:
    """Turn one Word into its part of the result, empty if it has no letters or digits."""
    kept = ""
    in_letter = False
    for char in word:
        # A combining mark belongs to the letter before it, if there is one.
        if not unicodedata.category(char).startswith("M"):
            in_letter = char.isalpha()
        kept += char if in_letter or char.isdigit() else " "
    return separator.join(kept.split())
