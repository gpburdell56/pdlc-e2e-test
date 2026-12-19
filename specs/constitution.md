# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3, standard library only; package `textkit/`, tests in `tests/` (`unittest`)
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI. For findings only: label `finding`, title `<NNN-slug>: …` or `component <name>: …`.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`
- **Merge method:** merge commits; head branches deleted on merge. Squash and rebase merges are also allowed by the repo; don't squash-merge stacked pull requests.
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- textkit uses the Python standard library only; it adds no third-party runtime dependencies.
- Public functions are pure: they do no I/O and keep no global state.
- Every public function has type hints and a docstring, and is exported from the `textkit` package.

## Spec limits

The defaults are in **Spec limits** in `.claude/rules/pdlc.md`. To override one for this project, write it here, e.g. "At most 16 acceptance criteria"; leave this empty to use the defaults.

<!-- - At most N acceptance criteria / N decisions / N lines -->

## Definition of done: additions

- Every public function is listed in `README.md` with a one-line description.
