# NNN-<change>: <what changes, in a few words>

<!-- specs/plans/NNN-<change>.md, on branch spec/NNN-<change>. This plan hands the work from /spec to
     /build; the spec on the same branch says what the behaviour is. Someone (or a subagent) with this
     plan and the repo checked out on its branch can do the work without asking anything. Refer to
     criteria, guarantees, decisions and terms by id and name; don't copy their text, so the spec
     stays the one place each is written. Write in plain language, as for specs; a plan describes a
     change, so "currently" and "will" are fine. /build ticks the boxes as it goes and deletes this file in
     its last commit. -->

## Goal
<!-- One or two sentences: the behaviour change and why it's wanted (the user's need, not the solution). -->

## Context
- **Size:** <small|full> — <why, as on the latest size line /spec wrote>
- **Capability spec:** `specs/NNN-slug/spec.md` on this branch (the spec wins if it and this plan ever disagree)
- **Component specs:** <`specs/components/<name>.md` for each component this work uses or changes, or "none">
- **Glossary:** `specs/glossary.md`; use its names in code and tests
- **What changed:** the spec change is the commit that added this plan; `git log --diff-filter=A -1 --format=%h -- <this file>` finds it, and `git show <hash> -- specs/` shows what changed, old wording included
- **Fixes findings:** <each open item this change fixes, as open_items.py lists it (`#N title`, or the item's text), or "none">

## Acceptance criteria
<!-- Every criterion this change adds, changes or removes, by id and the short name it has in the spec
     (guarantees G1… for a component). For a changed criterion, say in one line what has to change in
     code and tests; for a removed one, which tests go. List the guarantees of any component this
     work relies on too, marked (relied on). -->
- **ACn — <short name>** (added|changed|removed): <for changed or removed: what has to change in code and tests>

## Decisions
<!-- Each decision that constrains this work, by id and its choice in a few words. If this change
     replaced a decision, say so: the spec change commit shows the old one. -->
- **Dn — <choice in a few words>**

## Where to work
<!-- From the spec's Implementation section and a read of the code: files and functions to change, existing tests to
     extend, and patterns in the codebase to follow (with paths). -->

| AC | Test location | Code |
| --- | --- | --- |
| ACn | | |

## How to work
- **Run the tests:** `<test command from specs/constitution.md>`
- **Lint / typecheck:** `<command, or "none configured">`
- Test first, as `/build` and `.claude/rules/coding.md` say. In the specs, change only the Implementation section, to describe the code as built. Don't work outside this plan's scope: if a criterion or decision gets in the way, stop and tell the user to run `/spec`. A problem this plan doesn't cover becomes a `Finding:` line for the record, not a fix in this change.

## Tasks
<!-- Ordered, small; each is one or a few red → green → refactor cycles and names its AC ids.
     Include tasks to change or remove the tests of criteria that changed or were removed.
     /build writes each Red: and Green: line under its task, so that
     `check_specs.py --test-first` can count them for the record. A task /build adds for a
     criterion listed here is marked (added) after its ids:
     - [x] (AC3) …
       - Red: (AC3) test_ac3_rejects_empty_title fails: no ValueError raised
       - Green: (AC3) test_ac3_rejects_empty_title -->
- [ ] (ACn) …

## Definition of done
- [ ] Every task above is ticked
- [ ] Each acceptance criterion above has a passing test
- [ ] Full test suite passes; lint and typecheck pass, if configured
- [ ] The acceptance review is done and its BLOCKERs are fixed
<!-- Add one box for each item in the constitution's "Definition of done: additions", if any. -->

Then `/build`'s last commit deletes this file, with the record as its message: tests added, files changed, the review result, the Process line, findings, and a `Closes` line for each finding above. `/build` then opens the pull request with the record; without pull requests, the user is told which branch to merge.

## Out of scope
<!-- What not to do here, including nearby criteria that belong to other changes. -->
-
