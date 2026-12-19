# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3 (stdlib only), package `textkit/`; tests in `tests/` with `unittest`
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, reached with the `gh` CLI. Labels: `spec:NNN-slug` on every issue for a capability, plus `finding` on open problems.
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- textkit uses the Python standard library only; it adds no runtime dependencies. *(Assumed (headless))*
- Every public function is pure (no I/O, no global state) and has type hints and a docstring. *(Assumed (headless))*
- Tests use the standard library's `unittest`. *(Assumed (headless))*

## Spec limits

When a spec goes over a limit, `/spec` proposes splitting it into another capability instead of trimming requirements. Tune these for your project.

- At most **12** acceptance criteria
- At most **8** decisions
- At most **400** lines

## Definition of done: additions

- When the public API changes (a function is added, removed or changes behaviour), `README.md` is updated to match. *(Assumed (headless))*
