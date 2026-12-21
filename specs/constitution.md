# Project constitution

This project's facts and its own rules. Every PDLC skill (`/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3.15, standard library only; package `textkit`, tests in `tests/` using `unittest`.
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI, for findings and proposals only: labels `finding` and `proposal`, title `<NNN-slug>: …` or `component <name>: …`.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`.
- **Merge method:** merge commits or squash merges; squash merges keep the commit messages (`squash_merge_commit_message` is `COMMIT_MESSAGES`).
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- `textkit` uses the Python standard library only; it has no runtime dependencies.
- Every public function has type hints on its parameters and return value.
- Public functions are pure: they take text and return a value, with no file, network or console input or output.
- `textkit` supports Python 3.15 and later.

## Definition of done: additions

- Every public function has a docstring that says what it returns.
