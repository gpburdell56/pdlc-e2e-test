from textkit._runs import split_runs


def file_name(title: str) -> str:
    """Turn a Title into a File name.

    The Title's Runs (as Run splitting reads them, after Unicode NFC
    normalization) keep their letter case and are joined by single
    underscores.

    Raises:
        ValueError: if the Title has no letters or digits. The message
            shows the Title as given, as ``repr`` writes it.
    """
    runs = split_runs(title)
    if not runs:
        raise ValueError(f"title has no letters or digits: {title!r}")
    return "_".join(runs)
