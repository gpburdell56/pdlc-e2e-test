# Project constitution

This project's facts and its own rules. Every PDLC skill (`/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` may suggest changes but never applies them.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** <!-- e.g. TypeScript, Node 22 -->
- **Test command:** <!-- e.g. npm test -->
- **Lint / typecheck command:** <!-- e.g. npm run lint && npm run typecheck; "none configured" if there are none -->
- **Issue tracker:** <!-- where (e.g. GitHub Issues owner/name, Jira project KEY, Linear team), how Claude reaches it (gh CLI, MCP server), for findings and proposals only: labels finding and proposal, title '<NNN-slug>: …' or 'component <name>: …'. "none" is fine; "none configured" until chosen -->
- **Pull requests:** <!-- e.g. "GitHub pull requests on owner/name, via gh", or "none" (see Branches and pull requests in .claude/rules/pdlc.md) -->
- **Merge method:** <!-- e.g. "merge commits", or "squash, keeping the commit messages" -->
- **Specs live in:** `specs/NNN-capability/`

## Project principles

<!-- Rules that hold in this project only, e.g. "All public functions have type hints" or
     "Every API change is backwards compatible". A lesson /retro proposes for this project
     comes here once the user applies it. Leave empty until there is one. -->

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
