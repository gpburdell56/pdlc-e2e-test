import unicodedata


def join_title(title: str, separator: str, max_length: int) -> str:
    """Join the letters and digits of a Title into one name."""
    result = ""
    after_kept = False
    for char in unicodedata.normalize("NFC", title):
        # isalnum() rejects combining marks, such as Hindi vowel signs.
        is_mark = unicodedata.category(char).startswith("M")
        keep = char.isalnum() or (is_mark and after_kept)
        if keep:
            if result and not after_kept:
                result += separator
            result += char
        after_kept = keep
    if len(result) > max_length:
        # One place past the limit: a separator there leaves a full-length result.
        cut = result.rfind(separator, 0, max_length + 1)
        result = result[:cut] if cut != -1 else result[:max_length]
    return result
