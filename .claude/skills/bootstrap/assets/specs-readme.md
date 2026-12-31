# specs/

Spec-driven development for this repo. One folder per **capability**, kept for as long as the capability exists:

```
specs/
├── constitution.md        # this project's facts and rules (imported into CLAUDE.md)
├── glossary.md            # every domain term, actor and component, defined once
├── findings.md            # problems known but not fixed, one line each; only when there are any
├── components/
│   └── <name>.md          # /spec   — shared component: interface, guarantees, used by
├── plans/
│   └── 001-<change>.md    # /spec — the plan for one change; only on its spec branch, deleted by /build
└── 001-slugs/
    └── spec.md            # /spec   — living spec: goals, user journey, criteria, decisions
```

A capability spec starts with `# Capability NNN: <Name>`; a component spec with `# Component: <Name>`. The line under the heading, `Summary: …`, says in one line what the spec covers. Any other file you add here, such as `design.md`, needs that line too; `python3 .claude/skills/spec/scripts/check_specs.py --index` lists them all.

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

Ask for a change in plain words. Claude reads the specs, asks what is open, changes spec, tests and code together on a `change/<words>` branch, has it reviewed once by an agent that didn't write it, and hands you the branch to merge. A problem it leaves is a line in `findings.md`, deleted by the change that fixes it. `.claude/rules/change.md` has the steps.

To agree on the spec and a plan before anything is built, use the commands instead:

| Step | Command | Output |
| --- | --- | --- |
| Capture new work, write or revise the spec | `/spec <idea>` or `/spec NNN <change>` | `spec.md` (create or update) and the plan `specs/plans/NNN-<change>.md`, with a task checklist, on a `spec/NNN-<change>` branch |
| Build it test-first | `/build [NNN]` | tests and code on the spec branch; checklist ticked; the plan deleted in a commit that records what was done; a pull request for you to merge, with the change's retro |
| Bring an open branch up to date when it clashes with what merged since | `/sync [branch]` | a merge commit on that branch, reviewed; your merge of it is then a plain one |
| Look back | `/build`'s last step, or `/retro [NNN]` | the `Retro NNN:` commit's message, in the change's pull request; problems nobody had written down in `findings.md`; the lessons you approve in `constitution.md` |

`spec.md` holds the current state only. Each change has one plan on its branch, with its tasks as a checklist and enough context for anyone (or a subagent) to do the work from the plan alone; `/build` deletes it once the work is built, and its last commit message records what was done. Open problems are lines in `findings.md`, whichever way the change was made. Merged changes are never undone in place: changes are fixed forward in new spec changes. History is in git.

Change a spec only on a branch, with its code: the spec on the default branch always describes what is built, because each spec change merges together with its code. `/build` always works from the version on its branch.
