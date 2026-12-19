# specs/

Spec-driven development for this repo. One folder per **capability**, kept for as long as the capability exists:

```
specs/
├── constitution.md        # this project's facts, rules and spec limits (imported into CLAUDE.md)
├── glossary.md            # every domain term, actor and component, defined once
├── components/
│   └── <name>.md          # /spec   — shared component: interface, guarantees, used by
└── 001-slugs/
    ├── idea.md            # /idea   — ideas not yet in the spec (removed once specced)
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

Issues, `idea.md` and retros have no authority: when an issue differs from the spec, the spec wins.

## Flow

| Step | Command | Output |
| --- | --- | --- |
| Capture an idea | `/idea <description>` | added to an existing capability's `idea.md`, or a new folder, on a `spec/NNN-<change>` branch |
| Write or revise the spec (small changes start here) | `/spec [NNN] [change]` | `spec.md` (create or update) on that branch + one self-contained issue with a task checklist |
| Build it test-first | `/build [NNN]` | tests and code on the spec branch; checklist ticked; a pull request that closes the issue when you merge it |
| Look back | `/retro [NNN]` | `retros/YYYY-MM-DD.md` + proposed edits, in a pull request |

`spec.md` holds the current state only. Each change is one issue in the tracker named in `constitution.md`, labelled `spec:NNN-slug`, with its tasks as a checklist and enough context for anyone (or a subagent) to do the work from the issue alone. Open problems are issues labelled `finding`. Closed issues are never reopened: changes are fixed forward in new issues. History is in git.

Change a spec with `/spec`, which works on a branch: the spec on the default branch always describes what is built, because each spec change merges together with its code. `/build` always works from the version on its branch.
