---
paths:
  - "specs/plans/**"
---

# AI PDLC

These are the rules of the package's skills, such as `/spec` and `/build`, which read them first. A change asked for in plain words, with no command, is made in one step instead, as `.claude/rules/change.md` says: it has no plan, record or retro, and its branch is `change/<words>`. They come from the PDLC package and are the same in every project. Don't edit this file: APM replaces it on install. Project facts and project rules are in `specs/constitution.md`.

## Order of authority

When two of these disagree, the higher one wins:

1. **Package rules** — `.claude/rules/change.md`, `coding.md`, `specs.md` and this file: how work is done.
2. **Constitution** — `specs/constitution.md`: this project's facts and added rules.
3. **Glossary** — `specs/glossary.md`: what words mean.
4. **Component specs** — `specs/components/<name>.md`: what shared parts guarantee.
5. **Capability specs** — `specs/NNN-slug/spec.md`: what each capability does.
6. **Tests** — prove the specs.
7. **Code** — makes the tests pass.

- When two layers disagree, the higher one wins and the lower one is wrong. A test that contradicts the spec is a wrong test; code that fails a test is wrong code.
- A lower layer never changes a higher one. Work at a lower layer that needs a higher one to change stops and says so: suggest `/spec` for specs and the glossary, and ask the user for the constitution. A capability spec never overrides a component spec.
- Changes flow down: revise the spec first, then write a failing test, then change the code.
- The constitution may add rules or tighten these, but never contradict them. A project that needs a package rule loosened needs a change to the package.
- Plans, findings and retros have no authority. A plan points to a spec change (the criteria it adds, changes or removes, by id) and plans the work; when they differ, the spec wins and the plan is updated. Findings and retros are inputs.

## Principles

How each is done is in the other rules and the skills; these are the commitments behind them.

1. **The spec is the source of truth, and it is alive.** Every capability has one `specs/NNN-slug/spec.md` for as long as the capability exists. It describes the current behaviour only, and on the default branch it describes what is built, because a spec change and its code merge together. Code never diverges from it: `.claude/rules/coding.md` says what to do when it would.
2. **Plans hand over the work; `specs/findings.md` holds the open problems.** Each change gets one plan on its branch, which `/build` deletes in its last commit, whose message is the record of the change. A problem a change leaves is a line in that file, added on the change's branch and deleted by the change that fixes it, so it merges, and is reviewed, with the work. The skills write nothing in an issue tracker; only `/spec #N` reads one, for the issue it is given. Work is fixed forward: a merged change is never undone in place.
3. **One vocabulary.** Every domain term, actor and component is defined once, in `specs/glossary.md` and `specs/components/`; specs, plans and code use those names.
4. **Humans decide.** Claude proposes; the user approves changes to goals, scope, the glossary and the constitution in conversation before they are written, merges every change, and says yes to each lesson before `/retro` writes it in the constitution.
5. **Independent review.** Before a spec change and its plan are committed, and before the built work's record is committed and its pull request opened, an agent that didn't write the work reviews it: `/spec` asks `spec-reviewer`, `/build` asks `acceptance-reviewer`. `/sync` asks `acceptance-reviewer` before it commits a merge, and a one-step change asks it once, before it is handed over. Once the change's pull request is opened, `/retro`, as `/build`'s last step, asks `retro-reviewer` what the change teaches, except for a change whose records show no trouble, which gets a short retro without it. Each gets only the files, the plan and what the user said (the request or issue, the user's answers), never the author's reasoning, and reports without editing. Each round is a new agent, so that it reads the work again instead of checking its own earlier points. Reviews run at these points, or when the user asks. The constitution may add review points or rounds, but never remove one. A spec edited by hand isn't reviewed until `/spec` next runs on it.

## Branches and pull requests

A pull request is whatever the constitution's **Pull requests** line names: GitHub pull requests, GitLab merge requests or another host's equivalent, opened with the tool it names (on GitHub, `gh pr create`). Each change gets one pull request, opened once there is something to merge. With **Pull requests: none**, each step that would open one tells the user which branch to merge instead.

- **Without a remote,** the local branches take the place of origin's: read `origin/<default branch>` as `<default branch>` and `origin/spec/…` as `spec/…`, list the unmerged branches with `git branch --no-merged <default branch>`, and skip each fetch, pull and push. The rest stays the same.
- **Nothing reaches the default branch without the user's merge.** Every skill that writes files commits them on a branch and pushes it; none leaves files uncommitted:
  - `/bootstrap` commits on `pdlc/bootstrap` and opens a pull request. Merge it before running `/spec`.
  - `/spec` commits the spec change and its plan on `spec/NNN-<change>`, creating it, and pushes it. `/build` adds the tests and code on the same branch, deletes the plan in its last commit, and opens the pull request: one pull request for the spec change and its code. A change with nothing to build, such as a clearer sentence, gets no plan: `/spec` makes it in one step, as `.claude/rules/change.md` says.
  - `/retro` commits the change's retro on the change's own branch, as the message of a `Retro NNN:` commit, with the findings and the approved lessons it adds, so it joins its pull request.
  - `/sync` merges the default branch into an open `spec/*` or `change/*` branch and commits the result there, as a `Sync NNN:` merge commit, so that the user's merge of that branch is a plain one.
- **The user merges.** The skills never merge into the default branch. Merging is the point where a person accepts the spec change and its code together. It doesn't confirm a choice marked **Assumed…**: only their words do (`.claude/rules/specs.md`).
- **The record of a change is in git.** `/spec`'s commit message gives what the user asked for and the spec review; the message of `/build`'s last commit, which deletes the plan, gives the acceptance review and the process, and a `Closes` line for the issue the work was asked for in, if any. The pull request repeats it. `/retro` reads these from `git log`, so the merge method must keep commit messages (see **Merge method** in the constitution). Without pull requests (the constitution's **Pull requests** line says none), the user merges the branch their own way.
- **One open change per capability.** Before branching, run `git fetch --prune` and look for an unmerged branch for the capability among those `git branch -r --no-merged origin/<default branch>` lists: one named `origin/spec/NNN-<change>`. Run it as written, with no `--list` pattern or glob: zsh refuses a pattern that matches nothing, and its error looks like an empty list. The plan of branch `spec/NNN-<change>` is `specs/plans/NNN-<change>.md` on it; a branch without a plan has been built, or had nothing to build, and waits for the user's merge. A plan can be amended while it is on its branch, until `/build`'s last commit deletes it. Otherwise a new change to the capability waits until the open one is merged: say which branch it is and what it needs (`/build NNN`, or the user's merge), and start nothing. No skill rewrites a pushed branch.
- **Branches that no longer fit together.** Two changes made at the same time can clash, in git or only in meaning: one number taken twice, one rule moved into two components, one guarantee changed two ways. `/sync` brings the later one up to date, on its branch. It combines what the two changes mean, and asks the user where both decided the same thing differently.
- **No asking for git.** The skills create branches, commit, push and open pull requests without asking. The constitution may require asking first.
- **Commands as the allow rules write them.** `/bootstrap`'s rules in `.claude/settings.json` let the skills and their agents run git, `gh` and the package's scripts without a prompt, but only in the forms they list. Every Bash call starts in the project's root, so run each command from there, one per call: `git log …`, `python3 .claude/skills/<skill>/scripts/<script>.py …`, and the project's test command. Never `git -C <folder>`, an absolute path to a script, `python3 -c` or `python3 -I`, and no `;`, `&&`, `|` or `$(…)`; read files with Read and search them with the Grep tool (or `grep`, where a session has no Grep tool), and change them with Edit and Write, not with a script.
- **A script written on the fly is a gap in the package, or the project's own work.** For a step a skill gives (editing a file, writing a description or a record, counting), use the tool or script the skill names. If none fits, don't write one: do the step with Edit, Write and the allowed commands, and tell the user what the package lacks. A question about the project's own domain, such as what a library does with some input or what an example's expected output is, is the project's work, and a script for it is fine, run with the user's OK. In `/build`, prefer a test, which keeps the answer; in `/spec`, which writes no code, keep the script outside the project and put what it showed in the spec.

## Definition of done

Work on a plan is done when all of these hold, plus any additions in the constitution:

- All acceptance criteria in the current `spec.md` have passing tests.
- The full test suite passes; lint and typecheck pass, if configured.
- Every task in the plan is ticked, and `/build`'s last commit deletes the plan and carries the record of what was done.
- With pull requests: one pull request holds the spec change, tests and code. Without pull requests: the branch is pushed, if there is a remote.
- Every open problem found along the way is either fixed or a line in `specs/findings.md`, and each one the work fixes has its line deleted.
- `spec.md` matches what was built.
