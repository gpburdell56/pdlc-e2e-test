# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3 (standard library only), package `textkit`; tests use `unittest`
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on gpburdell56/pdlc-e2e-test, reached with the `gh` CLI. For findings only: label `finding`, title starting with the capability's folder name (`001-slugs: …`) or `component <name>: …`.
- **Pull requests:** GitHub pull requests on gpburdell56/pdlc-e2e-test, via `gh`
- **Merge method:** merge commits; head branches deleted on merge. Don't squash-merge: it breaks stacked pull requests.
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- textkit uses the Python standard library only; it has no runtime dependencies.
- Every public function is pure: it reads only its arguments, does no I/O and keeps no shared state.
- Every public function has type hints and a docstring, and is exported from the `textkit` package.

## Spec limits

The defaults are in **Spec limits** in `.claude/rules/pdlc.md`. To override one for this project, write it here, e.g. "At most 16 acceptance criteria"; leave this empty to use the defaults.

<!-- - At most N acceptance criteria / N decisions / N lines -->

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
