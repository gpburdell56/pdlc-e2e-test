# Findings

- no spec (`textkit/__init__.py`): `word_count` counts a dash that stands on its own as a word — `word_count("red - green")` gives 3, not 2
- no spec (`apm.yml`): the `bootstrap` package is listed by an absolute path on one person's computer, so nobody else can install it — run `apm install` in a clone on a computer without `/Users/simon/repos/ai-pdlc/bootstrap`
