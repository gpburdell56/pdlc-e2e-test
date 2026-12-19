# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** <!-- e.g. TypeScript, Node 22 -->
- **Test command:** <!-- e.g. npm test -->
- **Lint / typecheck command:** <!-- e.g. npm run lint && npm run typecheck; "none configured" if there are none -->
- **Issue tracker:** <!-- where (e.g. GitHub Issues owner/name, Jira project KEY, Linear team), how Claude reaches it (gh CLI, MCP server), for findings only: label finding, title '<NNN-slug>: …' or 'component <name>: …'. "none" is fine; "none configured" until chosen -->
- **Pull requests:** <!-- e.g. "GitHub pull requests on owner/name, via gh", or "none" (see Branches and pull requests in .claude/rules/pdlc.md) -->
- **Merge method:** <!-- e.g. "merge commits; head branches deleted on merge" -->
- **Specs live in:** `specs/NNN-capability/`

## Project principles

<!-- Rules that hold in this project only, e.g. "All public functions have type hints" or
     "Every API change is backwards compatible". Decisions that apply beyond one capability
     are promoted here by /retro. Leave empty until there is one. -->

## Spec limits

The defaults are in **Spec limits** in `.claude/rules/pdlc.md`. To override one for this project, write it here, e.g. "At most 16 acceptance criteria"; leave this empty to use the defaults.

<!-- - At most N acceptance criteria / N decisions / N lines -->

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
