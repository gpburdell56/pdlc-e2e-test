# Capability NNN: <Name>

> Living spec: it describes the current state of this capability. Terms are defined in `specs/glossary.md`; use them exactly and don't define terms here. Shared components are specified in `specs/components/` and referenced, not restated. Tasks are in each change's plan in `specs/plans/` on its branch; open problems are `finding` issues in the tracker; the record of changes and history are in git. `/build` always works from the current version. Keep within the Spec limits (defaults in `.claude/rules/pdlc.md`, overrides in `specs/constitution.md`).

## Summary
<!-- Two or three sentences: what this capability does and for whom. /idea reads this to route new ideas. -->

## Goals
-

## Non-goals
-

## User journey
<!-- The main successful path: numbered steps, each with the actor (a glossary term), what they
     do and see, and the AC ids it covers. About 10 steps at most. Then the important
     alternatives and failure paths, one line each, with AC ids. System internals go in Implementation. -->
1. **<Actor>** … → AC1

**Alternatives and failures**
- <when …> → AC2

## Requirements & acceptance criteria
<!-- The behaviour wanted now. Rewrite in place when it changes; ids are never reused.
     One criterion per behaviour someone had to decide, including error behaviour that is a
     product choice. Examples and edge cases go in tests, not here. -->

### AC1 — <short name>
- **Given** …
- **When** …
- **Then** …

## Decisions
<!-- Current choices that had more than one reasonable answer. Edit in place when one changes. -->
- **D1 — <choice>.** Chosen over <alternatives> because <reason>.

## Implementation
<!-- How the capability is built. -->

**Components used:** <glossary names, each linking to specs/components/<name>.md; or "none">

<!-- Code that belongs to this capability alone, data and API shapes, internal flow, risks.
     For each AC, the code that implements it and the test(s) that prove it. -->

| AC | Test location | Code |
| --- | --- | --- |
| AC1 | | |
