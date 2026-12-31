# Capability NNN: <Name>

Summary: <two or three sentences on this one line: what this capability does and for whom; /spec routes new work by it>

**Components used:** <glossary names, each linking to specs/components/<name>.md; or "none">

## Goals
<!-- What gets better for whom once this is in use, not what gets built. One line each. -->
- **Outcome:** <who can do what, or what gets better>. **Without it:** <how people manage without this capability, or "not known">. **Measured by:** <what would show it, or "not measured", and why>.

## Non-goals
<!-- What it leaves out on purpose, and the risks and limits its users should know. -->
-

## User journey
<!-- The main successful path: numbered steps, each with the actor (a glossary term), what they
     do and see, and the AC ids it covers. About 10 steps at most. Then the important
     alternatives and failure paths, one line each, with AC ids. No system internals: the code shows them. -->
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
<!-- Current choices that had more than one reasonable answer, also about how it is built, such as a
     library, when the reason isn't in the code. Edit in place when one changes. -->
- **D1 — <choice>.** Chosen over <alternatives> because <reason>.
