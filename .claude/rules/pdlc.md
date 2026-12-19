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
- Issues, `idea.md` and retros have no authority. An issue is a copy of the spec at one moment: when they differ, the spec wins and the issue is updated. Ideas and retros are inputs.

## Principles

1. **The spec is the source of truth, and it is alive.** Every capability has one `specs/NNN-slug/spec.md` that lives as long as the capability does. It describes the current behaviour only: the spec on the default branch describes what is built, because a spec change and its code merge together (see **Branches and pull requests**). Code follows the current spec. When code and spec diverge, revise the spec first, then write a failing test, then change the code; never leave them apart.
2. **The issue tracker holds the work.** Each change to a spec is one issue, with its tasks as a checklist; open problems are issues labelled `finding`. Work is fixed forward: closed issues are never reopened. History is in git and the tracker.
3. **Test first.** Every behaviour change starts with a failing test that expresses a criterion from the spec (see `.claude/rules/coding.md`).
4. **One vocabulary.** Every domain term, actor and component is defined once in `specs/glossary.md`; specs, issues and code use those names. Shared components are specified once in `specs/components/` and referenced, never restated.
5. **Small steps.** One task at a time, each leaving the test suite green.
6. **Acceptance criteria are testable.** Each criterion is written so an automated test can prove it (Given / When / Then).
7. **Humans decide scope.** Claude proposes; the user approves changes to goals, scope, the glossary and the constitution in conversation before they are written.
8. **Learn on purpose.** Each finished round of work gets a `/retro`. Lessons become proposed edits, applied by a human: to the constitution for this project, to the package for every project.
9. **Independent review.** Before an issue is filed and before it is closed, an agent that didn't write the work reviews it: `/spec` asks `spec-reviewer`, `/build` asks `acceptance-reviewer`. The reviewer gets only the files and the issue, never the author's reasoning, and reports without editing. The author fixes what it blocks or tells the user. Reviews run at these two points, or when the user asks; never otherwise. The constitution may add review points or rounds, but never remove one. A spec edited by hand isn't reviewed until `/spec` next runs on it.

## Branches and pull requests

- **One branch per spec change.** `/spec` creates `spec/NNN-<change>` from the default branch and commits the spec change there; `/build` adds the tests and code on the same branch and opens one pull request for both. A wording change gets its own branch and pull request too, opened by `/spec`.
- **The user merges.** The skills never merge. Merging is the point where a person accepts the spec change and its code together.
- **An issue closes when its pull request merges.** The pull request says `Closes #N`; `/build` posts the closing comment but leaves the issue open. Without pull requests (the constitution's **Pull requests** line says none), `/build` closes the issue itself and the user merges the branch their own way.
- **Changes to one capability stack.** If a capability already has an unmerged spec branch, the next change to it branches from that one, so it sees the earlier change; merge them in order.
- **No asking for git.** The skills create branches, commit, push and open pull requests without asking. Filing an issue still needs the user's OK, since others see it. The constitution may require asking first.

## Size of a change

Each change to a spec gets the process its size needs. The size depends on what the change does to the specs, not on how much code it takes.

- **Wording:** no acceptance criterion, decision or Implementation changes, e.g. a clearer sentence, a glossary term used correctly, a fixed link. `/spec` edits and validates the spec. There is no interview, no issue and no review, because there is no work to build.
- **Small:** one capability, and at most one criterion added, changed or removed (or a change to Implementation only). No decision, glossary entry, component or constitution changes. Skip `/idea` and run `/spec NNN <change>`. The interview covers only the questions the change itself opens. The issue, the reviews and test-first building are the same as for any change.
- **Full:** anything more. The whole cycle: `/idea` with its domain interview, then `/spec` with its build interview.

Before starting, Claude states the size and why, judged from the request and the current spec. When unsure, the size is full, and the user can always ask for full. Before filing, `/spec` measures the change itself with `python3 .claude/skills/spec/scripts/check_specs.py --size`. If the change has grown, the rest of the work follows the process for the larger size. The size never removes a review point (principle **Independent review**).

## Spec limits

Keep each `spec.md` small enough to read in one go: at most **12** acceptance criteria, **8** decisions and **400** lines, unless the constitution sets other limits. Over a limit, `/spec` proposes a split instead of trimming requirements.

## Definition of done

Work on an issue is done when all of these hold, plus any additions in the constitution:

- All acceptance criteria in the current `spec.md` have passing tests.
- The full test suite passes; lint and typecheck pass, if configured.
- Every task in the issue is ticked, the closing comment says what was done, and the pull request is open with the spec change, tests and code. The issue closes when its pull request merges.
- Every open problem found along the way is either fixed or filed as an issue labelled `finding`.
- `spec.md` matches what was built.
