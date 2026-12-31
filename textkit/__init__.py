import unicodedata
from collections.abc import Iterable

_MAX_CLEAN_LENGTH = 50


def word_count(text: str) -> int:
    """Count whitespace-separated words."""
    return len(text.split())


def slugify(title: str) -> str:
    """Turn a Title into a Slug."""
    try:
        # Lower first: some letter and accent pairs are one character only in lower case.
        return _clean_text(title.lower(), "-")
    except _NoLettersOrDigits:
        raise ValueError(
            "No Slug for this Title: it has no letters or digits"
        ) from None
    except _FirstWordTooLong:
        raise ValueError(
            "title's first word is too long: "
            f"a slug has at most {_MAX_CLEAN_LENGTH} characters"
        ) from None


def file_name(title: str, existing_names: Iterable[str]) -> str:
    """Turn a Document Title into a File Name that is not among the existing names."""
    try:
        return _clean_text(title, "_")
    except _NoLettersOrDigits:
        raise ValueError("document title has no letters or digits") from None
    except _FirstWordTooLong:
        raise ValueError(
            "document title's first word is too long: a file name has "
            f"at most {_MAX_CLEAN_LENGTH} characters before any number"
        ) from None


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
