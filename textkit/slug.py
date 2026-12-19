from textkit._title_folding import join_within, title_words

MAX_SLUG_LENGTH = 50


def slugify(title: str) -> str:
    """Turn a title into a URL slug: lowercase ASCII letters and digits joined by single hyphens.

    Accents are removed from letters; every other character is a separator.
    The slug is at most 50 characters (MAX_SLUG_LENGTH): a longer one is cut after
    its last whole word that fits, or at 50 characters if its first word is longer.
    Raises ValueError, whose message quotes the title, if the title has no ASCII letters or digits.
    """
    return join_within([word.lower() for word in title_words(title)], "-", MAX_SLUG_LENGTH)
