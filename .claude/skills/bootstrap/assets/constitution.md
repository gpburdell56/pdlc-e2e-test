# Project constitution

This project's facts and its own rules. Every PDLC skill (`/spec`, `/build`, `/retro`) reads this file. Change it on purpose, with the user's approval; `/retro` proposes lessons for it and writes in only those the user approves.

The rules shared by every project that uses the PDLC — order of authority, principles and the base definition of done — are in `.claude/rules/pdlc.md`, installed with the package. This file may add rules or tighten those, but never contradict them.

## Project

- **Stack:** <!-- e.g. TypeScript, Node 22 -->
- **Test command:** <!-- e.g. npm test -->
- **Lint / typecheck command:** <!-- e.g. npm run lint && npm run typecheck; "none configured" if there are none -->
- **Issue tracker:** <!-- where people file issues (e.g. GitHub Issues owner/name, Jira project KEY, Linear team) and how Claude reads one (gh CLI, MCP server), for /spec <issue>; or "none". The skills write nothing there -->
- **Pull requests:** <!-- e.g. "GitHub pull requests on owner/name, via gh", or "none" (see Branches and pull requests in .claude/rules/pdlc.md) -->
- **Merge method:** <!-- e.g. "merge commits", or "squash, keeping the commit messages" -->
- **Specs live in:** `specs/NNN-capability/`

## Project principles

<!-- Rules that hold in this project only, e.g. "All public functions have type hints" or
     "Every API change is backwards compatible". A lesson /retro proposes for this project
     comes here once the user approves it. Leave empty until there is one. -->

## Definition of done: additions

<!-- Items this project adds to the definition of done in .claude/rules/pdlc.md,
     e.g. "Coverage stays at or above 90%" or "The changelog entry is written". -->
