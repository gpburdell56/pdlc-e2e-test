# Component: <Name>

Summary: <one or two sentences on this one line, in glossary terms: what it does and why it is shared>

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
