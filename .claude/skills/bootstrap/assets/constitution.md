# Project constitution

This project's facts and its own rules. Every PDLC skill (`/idea`, `/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** <!-- e.g. TypeScript, Node 22 -->
- **Test command:** <!-- e.g. npm test -->
- **Lint / typecheck command:** <!-- e.g. npm run lint && npm run typecheck; "none configured" if there are none -->
- **Issue tracker:** <!-- where (e.g. GitHub Issues owner/name, Jira project KEY, Linear team), how Claude reaches it (gh CLI, MCP server), labels: spec:NNN-slug on every issue, plus finding on open problems. "none configured" until chosen -->
- **Pull requests:** <!-- e.g. "GitHub pull requests on owner/name, via gh"; or "none": the user merges spec/* branches their own way and /build closes issues itself -->
- **Specs live in:** `specs/NNN-capability/`

## Project principles

<!-- Rules that hold in this project only, e.g. "All public functions have type hints" or
     "Every API change is backwards compatible". Decisions that apply beyond one capability
     are promoted here by /retro. Leave empty until there is one. -->

## Spec limits

When a spec goes over a limit, `/spec` proposes splitting it into another capability instead of trimming requirements. Tune these for your project.

- At most **12** acceptance criteria
- At most **8** decisions
- At most **400** lines

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
