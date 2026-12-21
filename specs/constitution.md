# Project constitution

This project's facts and its own rules. Every PDLC skill (`/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3, standard library only; package `textkit`, tests in `tests/` with `unittest`.
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI, for findings and proposals only: labels `finding` and `proposal`, title `<NNN-slug>: …` or `component <name>: …`.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`.
- **Merge method:** merge commits, or squash keeping the commit messages (the repo's squash message is set to the commit messages).
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- `textkit` uses the Python standard library only; it has no runtime dependencies.
- Every public function has type hints and a docstring.
- Public functions are pure: they do no I/O and never change their arguments.

## Definition of done: additions

