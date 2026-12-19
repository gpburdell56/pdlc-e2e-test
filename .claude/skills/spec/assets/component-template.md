# Component: <Name>

> Shared component used by more than one capability. Its glossary entry is in `specs/glossary.md`. Capability specs reference this file and never restate its behaviour; change this spec first, then the capabilities under **Used by**. Current state only; history is in git and the tracker (label `component:<name>`).

## Purpose
<!-- One or two sentences: what it does and why it is shared. Use glossary terms. -->

## Interface
<!-- The contract callers rely on: functions, endpoints, events, data shapes, errors. -->

## Guarantees
<!-- Testable promises to every caller, ids G1, G2… never reused. -->

### G1 — <short name>
- **Given** …
- **When** …
- **Then** …

## Decisions
<!-- Choices with more than one reasonable answer, with alternatives and reason. -->
- **D1 — <choice>.** Chosen over <alternatives> because <reason>.

## Implementation
<!-- How it is built: modules and files, dependencies, risks. For each guarantee, the code and test(s). -->

| G | Test location | Code |
| --- | --- | --- |
| G1 | | |

## Used by
<!-- Every capability that depends on this component. Keep in step with their Implementation sections. -->
- `specs/NNN-slug/spec.md`
