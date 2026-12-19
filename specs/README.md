# specs/

Spec-driven development for this repo. One folder per **capability**, kept for as long as the capability exists:

```
specs/
├── constitution.md        # this project's facts, rules and spec limits (imported into CLAUDE.md)
├── glossary.md            # every domain term, actor and component, defined once
├── components/
│   └── <name>.md          # /spec   — shared component: interface, guarantees, used by
├── plans/
│   └── 001-<change>.md    # /idea, /spec — the plan for one change; only on its spec branch, deleted by /build
└── 001-slugs/
    ├── spec.md            # /spec   — living spec: user journey, criteria, decisions, implementation
    └── retros/
        └── YYYY-MM-DD.md  # /retro  — one file per round of work
```

A capability spec starts with `# Capability NNN: <Name>`; a component spec with `# Component: <Name>`.

## Order of authority

When two disagree, the higher one wins and the lower one is changed to match. The full rules are in `.claude/rules/pdlc.md`, installed with the PDLC package.

| | File | Says |
| --- | --- | --- |
| 1 | `.claude/rules/` (package rules) | how work is done, in every project |
| 2 | `specs/constitution.md` | this project's facts and added rules |
| 3 | `specs/glossary.md` | what words mean |
| 4 | `specs/components/<name>.md` | what shared parts guarantee |
| 5 | `specs/NNN-slug/spec.md` | what each capability does |
| 6 | tests | prove the specs |
| 7 | code | makes the tests pass |

Plans, findings and retros have no authority: when a plan differs from the spec, the spec wins.

## Flow

| Step | Command | Output |
| --- | --- | --- |
| Capture an idea | `/idea <description>` | the start of a plan, `specs/plans/NNN-<change>.md`, on a `spec/NNN-<change>` branch |
| Write or revise the spec (small changes start here) | `/spec [NNN] [change]` | `spec.md` (create or update) and the plan, with a task checklist, on that branch; a draft pull request |
| Build it test-first | `/build [NNN]` | tests and code on the spec branch; checklist ticked; the plan deleted in a last commit that records what was done; the pull request marked ready for you to merge |
| Look back | `/retro [NNN]` | `retros/YYYY-MM-DD.md` + proposed edits, in a pull request; the round's findings filed as issues |

`spec.md` holds the current state only. Each change has one plan on its branch, with its tasks as a checklist and enough context for anyone (or a subagent) to do the work from the plan alone; `/build` deletes it once the work is built, and its last commit message records what was done. Open problems are issues labelled `finding` in the tracker named in `constitution.md`, each titled with its capability. Merged changes are never undone in place: changes are fixed forward in new spec changes. History is in git.

Change a spec with `/spec`, which works on a branch: the spec on the default branch always describes what is built, because each spec change merges together with its code. `/build` always works from the version on its branch.
