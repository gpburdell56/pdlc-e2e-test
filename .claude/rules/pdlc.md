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

How each is done is in the other rules and the skills; these are the commitments behind them.

1. **The spec is the source of truth, and it is alive.** Every capability has one `specs/NNN-slug/spec.md` for as long as the capability exists. It describes the current behaviour only, and on the default branch it describes what is built, because a spec change and its code merge together. Code never diverges from it: `.claude/rules/coding.md` says what to do when it would.
2. **Plans hand over the work; the tracker holds findings and proposals.** Each change gets one plan on its branch, which `/build` deletes in its last commit, whose message is the record of the change. The issue tracker holds only what `/retro` files once the user chooses: open problems, labelled `finding`, and lessons to apply, labelled `proposal`. Git keeps what is open, not the tracker: each retro's Decisions lines, and a `Closes` line in the commit that fixes or applies one. So the skills only file issues in the project's tracker; only `/spec #N` reads one. A problem with the package itself, or a change to it, goes back to the package's repo, named in `/retro`, for its collaborators to fix for every project. Work is fixed forward: a merged change is never undone in place.
3. **One vocabulary.** Every domain term, actor and component is defined once, in `specs/glossary.md` and `specs/components/`; specs, plans and code use those names.
4. **Humans decide.** Claude proposes; the user approves changes to goals, scope, the glossary and the constitution in conversation before they are written, merges every change, and applies every lesson `/retro` proposes.
5. **Independent review.** Before a spec change and its plan are committed, and before the built work's record is committed and its pull request opened, an agent that didn't write the work reviews it: `/spec` asks `spec-reviewer`, `/build` asks `acceptance-reviewer`. Once the change's pull request is opened, `/retro`, as `/build`'s last step, asks `retro-reviewer` what the change teaches. Each gets only the files, the plan and the data the skill read (open findings, the user's answers), never the author's reasoning, and reports without editing. Reviews run at these points, or when the user asks. The constitution may add review points or rounds, but never remove one. A spec edited by hand isn't reviewed until `/spec` next runs on it.

## Branches and pull requests

A pull request is whatever the constitution's **Pull requests** line names: GitHub pull requests, GitLab merge requests or another host's equivalent, opened with the tool it names (on GitHub, `gh pr create`). Each change gets one pull request, opened once there is something to merge. With **Pull requests: none**, each step that would open one tells the user which branch to merge instead.

- **Nothing reaches the default branch without the user's merge.** Every skill that writes files commits them on a branch and pushes it; none leaves files uncommitted:
  - `/bootstrap` commits on `pdlc/bootstrap` and opens a pull request. Merge it before running `/spec`.
  - `/spec` commits the spec change and its plan on `spec/NNN-<change>`, creating it, and pushes it. `/build` adds the tests and code on the same branch, deletes the plan in its last commit, and opens the pull request: one pull request for the spec change and its code. For a wording change, `/spec` opens the pull request and writes no plan.
  - `/retro` commits the change's retro on the change's own branch, as the message of a `Retro NNN:` commit with no files, so it joins its pull request.
- **The user merges.** The skills never merge. Merging is the point where a person accepts the spec change and its code together.
- **The record of a change is in git.** `/spec`'s commit message gives the size and the spec review; the message of `/build`'s last commit, which deletes the plan, gives the acceptance review, the process and findings, and a `Closes` line for each `finding` the work fixes. The pull request repeats it. `/retro` reads these from `git log`, so the merge method must keep commit messages (see **Merge method** in the constitution). Without pull requests (the constitution's **Pull requests** line says none), the user merges the branch their own way.
- **One open change per capability.** Before branching, run `git fetch --prune` and look for an unmerged branch for the capability: `git branch -r --no-merged origin/<default branch> --list 'origin/spec/NNN-*'`. The plan of branch `spec/NNN-<change>` is `specs/plans/NNN-<change>.md` on it; a branch without a plan has been built, or was a wording change, and waits for the user's merge. A plan can be amended while it is on its branch, until `/build`'s last commit deletes it. Otherwise a new change to the capability waits until the open one is merged: say which branch it is and what it needs (`/build NNN`, or the user's merge), and start nothing. No skill rewrites a pushed branch.
- **No asking for git.** The skills create branches, commit, push and open pull requests without asking. Filing an issue still needs the user's OK, since others see it: `/retro` shows the change's findings and proposals in one list, a package issue as it would be sent, and asks once, for each, file (or send), not now, or no, and its commit records each answer. The constitution may require asking first.

## Size of a change

Each change to a spec gets the process its size needs. The size depends on what the change does to the specs, not on how much code it takes.

- **Wording:** no acceptance criterion, decision or Implementation changes, and no code needs to change, e.g. a clearer sentence, a glossary term used correctly, a fixed link. `/spec` edits and validates the spec on a branch and opens its pull request. There is no plan and no review, because there is no work to build.
- **Small:** one capability, and at most one criterion added, changed or removed (or a change to Implementation only, or no spec change at all when the code doesn't do what the spec already says: a bug). No decision, glossary entry, component or constitution changes. Run `/spec NNN <change>`; it skips the domain interview. The plan, the reviews and test-first building are the same as for any change.
- **Full:** anything more, and every new capability. The whole cycle: a domain interview, then the build interview.

A component spec is sized the same way, except that a small change can't touch one: a change to its wording only is wording, and any change to its guarantees, decisions or Implementation is full.

How deep each interview goes for each size is in `.claude/rules/grill.md`.

Claude judges the size from the request and the current spec, and states it before any interview question or edit, on a line of its own: the **size line**, `Size: <wording|small|full> — <why>`, such as `Size: small — only AC4 changes; no decision, term or component does.` Keep it plain, without bold, so both the user and a test can find it. When unsure, the size is full, and the user can always ask for full. Before committing, `/spec` measures the change itself with `python3 .claude/skills/spec/scripts/check_specs.py --size`. If the change has grown, the rest of the work follows the process for the larger size. The size never removes a review point (principle **Independent review**).

## Definition of done

Work on a plan is done when all of these hold, plus any additions in the constitution:

- All acceptance criteria in the current `spec.md` have passing tests.
- The full test suite passes; lint and typecheck pass, if configured.
- Every task in the plan is ticked, and `/build`'s last commit deletes the plan and carries the record of what was done.
- With pull requests: one pull request holds the spec change, tests and code. Without pull requests: the branch is pushed.
- Every open problem found along the way is either fixed or written down as a finding in the record, for `/retro` to file.
- `spec.md` matches what was built.
