# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3 (standard library only), package `textkit`
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI. Labels: `spec:NNN-slug` on every issue for a capability, plus `finding` on open problems.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`
- **Merge method:** merge commits (rebase-merge also fine); head branches deleted on merge. Squash-merge is enabled on the repo but breaks stacked pull requests: if used, stacked branches must be rebased by hand.
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- `textkit` uses the Python standard library only; it adds no runtime dependencies. *(Assumed (headless))*
- Public functions are pure (no I/O, no global state), with type hints and a docstring. *(Assumed (headless))*
- Tests use `unittest` and live in `tests/`. *(Assumed (headless))*

## Spec limits

The defaults are in **Spec limits** in `.claude/rules/pdlc.md`. To override one for this project, write it here, e.g. "At most 16 acceptance criteria"; leave this empty to use the defaults.

<!-- - At most N acceptance criteria / N decisions / N lines -->

## Definition of done: additions

- Every new public function is exported from `textkit/__init__.py`. *(Assumed (headless))*
- `README.md` is updated when how to use or test the package changes. *(Assumed (headless))*
