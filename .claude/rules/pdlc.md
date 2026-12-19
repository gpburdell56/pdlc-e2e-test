# AI PDLC

These rules come from the PDLC package and are the same in every project. Don't edit this file: APM replaces it on install. Project facts and project rules are in `specs/constitution.md`.

## Order of authority

When two of these disagree, the higher one wins:

1. **Package rules** — `.claude/rules/pdlc.md`, `coding.md`, `specs.md`: how work is done.
2. **Constitution** — `specs/constitution.md`: this project's facts and added rules.
3. **Glossary** — `specs/glossary.md`: what words mean.
4. **Component specs** — `specs/components/<name>.md`: what shared parts guarantee.
5. **Capability specs** — `specs/NNN-slug/spec.md`: what each capability does.
6. **Tests** — prove the specs.
7. **Code** — makes the tests pass.

- When two layers disagree, the higher one wins and the lower one is wrong. A test that contradicts the spec is a wrong test; code that fails a test is wrong code.
- A lower layer never changes a higher one. Work at a lower layer that needs a higher one to change stops and says so: suggest `/spec` for specs and the glossary, and ask the user for the constitution. A capability spec never overrides a component spec.
- Changes flow down: revise the spec first, then write a failing test, then change the code.
- The constitution may add rules or tighten these, but never contradict them. A project that needs a package rule loosened changes the package; `/retro` proposes it.
- Plans, findings and retros have no authority. A plan points to a spec change (the criteria it adds, changes or removes, by id) and plans the work; when they differ, the spec wins and the plan is updated. Findings and retros are inputs.

## Principles

1. **The spec is the source of truth, and it is alive.** Every capability has one `specs/NNN-slug/spec.md` that lives as long as the capability does. It describes the current behaviour only: the spec on the default branch describes what is built, because a spec change and its code merge together (see **Branches and pull requests**). Code follows the current spec. When code and spec diverge, revise the spec first, then write a failing test, then change the code; never leave them apart.
2. **Plans hand over the work; the tracker holds findings.** Each change to a spec gets one plan on its branch, `specs/plans/NNN-<change>.md` for branch `spec/NNN-<change>`, with its tasks as a checklist; `/build` deletes it in its last commit, whose message is the record of the change. The issue tracker holds only open problems, as issues labelled `finding`. Work is fixed forward: a merged change is never undone in place; a later change is a new spec change. History is in git.
3. **Test first.** Every behaviour change starts with a failing test that expresses a criterion from the spec (see `.claude/rules/coding.md`).
4. **One vocabulary.** Every domain term, actor and component is defined once in `specs/glossary.md`; specs, plans and code use those names. Shared components are specified once in `specs/components/` and referenced, never restated.
5. **Small steps.** One task at a time, each leaving the test suite green.
6. **Acceptance criteria are testable.** Each criterion is written so an automated test can prove it (Given / When / Then).
7. **Humans decide scope.** Claude proposes; the user approves changes to goals, scope, the glossary and the constitution in conversation before they are written.
8. **Learn on purpose.** Each finished round of work gets a `/retro`. Lessons become proposed edits, applied by a human: to the constitution for this project, to the package for every project.
9. **Independent review.** Before a spec change and its plan are committed, and before its pull request is opened or marked ready, an agent that didn't write the work reviews it: `/spec` asks `spec-reviewer`, `/build` asks `acceptance-reviewer`. The reviewer gets only the files and the plan, never the author's reasoning, and reports without editing. The author fixes what it blocks or tells the user. Reviews run at these two points, or when the user asks; never otherwise. The constitution may add review points or rounds, but never remove one. A spec edited by hand isn't reviewed until `/spec` next runs on it.

## Branches and pull requests

- **Nothing reaches the default branch without the user's merge.** Every skill that writes files commits them on a branch and pushes it; none leaves files uncommitted:
  - `/bootstrap` commits on `pdlc/bootstrap` and opens a pull request. Merge it before running `/idea`.
  - `/idea` creates `spec/NNN-<change>` and commits the start of its plan there, `specs/plans/NNN-<change>.md`; `/spec` continues on that branch.
  - `/spec` commits the spec change and its plan on `spec/NNN-<change>`, creating it if `/idea` didn't, and opens a draft pull request. `/build` adds the tests and code on the same branch, deletes the plan in its last commit, and marks the pull request ready: one pull request for the spec change and its code. For a wording change, `/spec` opens a ready pull request and writes no plan.
  - `/retro` commits on `retro/NNN-YYYY-MM-DD` and opens a pull request.
- **The user merges.** The skills never merge. Merging is the point where a person accepts the spec change and its code together.
- **The record of a change is in git.** `/spec`'s commit message gives the size and the spec review; the message of `/build`'s last commit, which deletes the plan, gives the acceptance review, the process, workarounds and findings, and `Closes #M` for each `finding` the work fixes. The pull request repeats it. `/retro` reads these from `git log`, so the merge method must keep commit messages (see **Merge method** in the constitution). Without pull requests (the constitution's **Pull requests** line says none), the user merges the branch their own way.
- **Changes to one capability stack.** Before branching, run `git fetch --prune` and look for an unmerged branch for the capability: `git branch -r --no-merged origin/<default branch> --list 'origin/spec/NNN-*'`. A branch whose plan has no tasks yet came from `/idea`: continue on it. Otherwise branch from it and record it in the plan's **Stacks on** line. Build stacked changes and merge them in order: before building, `/build` rebases a stacked branch onto its base (or onto the default branch once the base has merged) and force-pushes it with `--force-with-lease`; the skills rewrite only `spec/*` branches they created. A stacked pull request targets its base branch and its body starts with "Merge after #N"; `/spec` writes that when it opens the draft. Stacks stay clean with merge commits or rebase-merge and head branches deleted on merge, because the host then retargets the next pull request by itself; squash-merge breaks them. The constitution's **Merge method** line says which the project uses.
- **No asking for git.** The skills create branches, commit, push and open pull requests, drafts included, without asking. Filing a `finding` issue still needs the user's OK, since others see it: `/retro` shows the round's findings first. The constitution may require asking first.

## Size of a change

Each change to a spec gets the process its size needs. The size depends on what the change does to the specs, not on how much code it takes.

- **Wording:** no acceptance criterion, decision or Implementation changes, e.g. a clearer sentence, a glossary term used correctly, a fixed link. `/spec` edits and validates the spec on a branch and opens its pull request. There is no plan and no review, because there is no work to build.
- **Small:** one capability, and at most one criterion added, changed or removed (or a change to Implementation only). No decision, glossary entry, component or constitution changes. Skip `/idea` and run `/spec NNN <change>`. The plan, the reviews and test-first building are the same as for any change.
- **Full:** anything more. The whole cycle: `/idea`, then `/spec`.

A component spec is sized the same way, except that a small change can't touch one: a change to its wording only is wording, and any change to its guarantees, decisions or Implementation is full.

How deep each interview goes for each size is in `.claude/rules/grill.md`.

Claude judges the size from the request and the current spec, and states it before any interview question or edit, on a line of its own: the **size line**, `Size: <wording|small|full> — <why>`, such as `Size: small — only AC4 changes; no decision, term or component does.` Keep it plain, without bold, so both the user and a test can find it. When unsure, the size is full, and the user can always ask for full. Before committing, `/spec` measures the change itself with `python3 .claude/skills/spec/scripts/check_specs.py --size`. If the change has grown, the rest of the work follows the process for the larger size. The size never removes a review point (principle **Independent review**).

## Spec limits

Keep each `spec.md` small enough to read in one go: at most **12** acceptance criteria, **8** decisions and **400** lines, unless the constitution sets other limits. Over a limit, `/spec` proposes a split instead of trimming requirements.

## Definition of done

Work on a plan is done when all of these hold, plus any additions in the constitution:

- All acceptance criteria in the current `spec.md` have passing tests.
- The full test suite passes; lint and typecheck pass, if configured.
- Every task in the plan is ticked, and `/build`'s last commit deletes the plan and carries the record of what was done.
- With pull requests: the pull request holds the spec change, tests and code, and is marked ready. Without pull requests: the branch is pushed.
- Every open problem found along the way is either fixed or written down as a finding in the record, for `/retro` to file.
- `spec.md` matches what was built.
