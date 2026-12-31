# Project constitution

This project's facts and its own rules. Every PDLC skill (`/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` proposes lessons for it and writes in only those the user approves.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** Python 3, standard library only; the package is `textkit/`, the tests are in `tests/` and use `unittest`
- **Test command:** `python3 -m unittest`
- **Lint / typecheck command:** none configured
- **Issue tracker:** GitHub Issues on `gpburdell56/pdlc-e2e-test`, read with the `gh` CLI (`gh issue view <number>`)
- **Pull requests:** GitHub pull requests on `gpburdell56/pdlc-e2e-test`, via `gh`
- **Merge method:** merge commits, which keep the commit messages. GitHub also allows rebase merges and squash merges here, and both keep the messages too. **Assumed (headless)**
- **Specs live in:** `specs/NNN-capability/`

## Project principles

- `textkit` uses only the Python standard library at run time. **Assumed (headless)**
- Every public function has type hints and a one-line docstring. **Assumed (headless)**
- Public functions work only on the values the Caller passes in: they read and write no files, network or stored data. **Assumed (headless)**

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
