<!-- Title: NNN-slug: <what changes, in a few words>
     Labels: spec:NNN-slug (and component:<name> for a component change, with spec:NNN-slug for each affected capability)
     This issue must be enough on its own: someone (or a subagent) with only this issue and
     the repo checked out can do the work without asking anything. -->

## Goal
<!-- One or two sentences: the behaviour change and why it's wanted (the user's need, not the solution). -->

## Context
- **Capability spec:** `specs/NNN-slug/spec.md` (the spec wins if it and this issue ever disagree)
- **Component specs:** <`specs/components/<name>.md` for each component this work uses or changes, or "none">
- **Branch:** <`spec/NNN-<change>`: the branch that holds the spec change; build on it>
- **Stacks on:** <the unmerged spec branch this one was cut from, or "none">
- **Spec change:** <commit hash of the spec change on that branch>
- **Related issues:** <links, or "none found">

## Terms
<!-- Copied from specs/glossary.md: every domain term, actor and component this issue uses, with its definition. -->
- **<Term>** (<type>): <definition>

## Acceptance criteria
<!-- Copied verbatim from the spec, ids included (guarantees G1… for a component). Only the criteria this issue adds or changes.
     Also copy the guarantees of any component this work relies on.
     For a changed criterion, show the old wording too and what has to change in code and tests. -->

### ACn — <short name>
- **Given** …
- **When** …
- **Then** …

## Decisions
<!-- Copied verbatim from the spec: every decision that constrains this work, with its reason.
     If this change replaces a decision, say what it replaced. -->
- **Dn — <choice>.** Chosen over <alternatives> because <reason>.

## Where to work
<!-- From the spec's Implementation section and a read of the code: files and functions to change, existing tests to
     extend, and patterns in the codebase to follow (with paths). -->

| AC | Test location | Code |
| --- | --- | --- |
| ACn | | |

## How to work
- **Run the tests:** `<test command from specs/constitution.md>`
- **Lint / typecheck:** `<command, or "none configured">`
- **Test first:** for each task write a failing test, watch it fail for the right reason, make the smallest change that passes, refactor with the suite green.
- **Don't** weaken or delete tests to pass, change `specs/`, or work outside this issue's scope. If the spec looks wrong or a decision gets in the way, stop and comment here.
- **Keep it simple:** the simplest working implementation; no features, abstractions or error handling for scenarios that can't happen.
- **Boundaries:** treat external input (user input, files, network, external APIs) as untrusted and validate it once, where it enters the system.
- **Secrets and access:** never commit secrets; read them from environment variables or a secret manager. Give any credential or tool the least privilege it needs.
- **Problems found that this issue doesn't cover:** comment here and propose a new issue labelled `finding`; don't fix them in this change.

## Tasks
<!-- Ordered, small; each is one or a few red → green → refactor cycles and names its AC ids. -->
- [ ] (ACn) …

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] A closing comment lists the tests added and files changed
- [ ] A pull request for the branch says `Closes #<this issue>` (the issue closes when it merges); skip this box without pull requests
<!-- Add one box for each item in the constitution's "Definition of done: additions", if any. -->

## Out of scope
<!-- What not to do here, including nearby criteria that belong to other issues. -->
-
