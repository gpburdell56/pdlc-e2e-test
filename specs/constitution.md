# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3 (standard library only), package `textkit/`, tests in `tests/`
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI. Labels: `spec:NNN-slug` on every issue for a capability, plus `finding` on open problems.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`
- **Merge method:** merge commits (rebase-merge also fine; avoid squash-merge, which breaks stacked pull requests); head branches deleted on merge
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- **Standard library only.** `textkit` has no runtime dependencies outside the Python standard library. *(Assumed (headless))*
- **Pure functions.** Public functions take text and return a value; they do no I/O and keep no global state. *(Assumed (headless))*
- **Typed and documented.** Every public function has type hints and a docstring. *(Assumed (headless))*
- **Backwards compatible.** A public function's signature and documented behaviour don't change in a breaking way; new behaviour is added alongside. *(Assumed (headless))*

## Spec limits

The defaults are in **Spec limits** in `.claude/rules/pdlc.md`. To override one for this project, write it here, e.g. "At most 16 acceptance criteria"; leave this empty to use the defaults.

<!-- - At most N acceptance criteria / N decisions / N lines -->

## Definition of done: additions

- `README.md` mentions every public function of `textkit`. *(Assumed (headless))*
