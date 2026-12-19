from textkit._runs import fit_runs, split_runs

_MAX_LENGTH = 50


def file_name(title: str) -> str:
    """Turn a Title into a File name.

    The Title's Runs (as Run splitting reads them, after Unicode NFC
    normalization) keep their letter case and are joined by single
    underscores, keeping the leading Runs that fit in 50 characters (the
    first Run alone is cut to 50 if it is longer).

    Raises:
        ValueError: if the Title has no letters or digits. The message
            shows the Title as given, as ``repr`` writes it.
    """
    runs = split_runs(title)
    if not runs:
        raise ValueError(f"title has no letters or digits: {title!r}")
    return fit_runs(runs, "_", _MAX_LENGTH)
