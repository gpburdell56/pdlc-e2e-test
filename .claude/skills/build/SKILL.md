---
name: build
description: Build a planned spec change test first (red, green, refactor) from its plan in specs/plans/ on the spec branch, ticking the plan's checklist, then record what was done in the last commit (which deletes the plan) and open its pull request. Use when the user runs /build.
disable-model-invocation: true
argument-hint: "[NNN] [branch]"
---

# /build — implement the current spec, test first

Read `.claude/rules/pdlc.md` first: the steps below rely on its rules, and it isn't loaded by itself.

## Choose the work

- Capability: `specs/NNN-*/` if $ARGUMENTS starts with a number. Otherwise the one with a plan to build: the unmerged `spec/*` branches that still have a plan, found as below for every capability. If there is one, build it and say which; if there are several, ask the user which; if none, say so and suggest `/spec`.
- Read `specs/constitution.md` for the test, lint and typecheck commands.
- Find the plans to build: the unmerged `spec/NNN-*` branches for the capability, found as **Branches and pull requests** in `.claude/rules/pdlc.md` says, or the branch given in $ARGUMENTS. Skip a branch without a plan. If the first line of its last `Spec NNN:` commit ends with `(review open)`, don't build it: its spec has a BLOCKER nobody accepted. Say which, and suggest `/spec NNN`. If the branch in $ARGUMENTS is built and has only fallen behind the default branch, or conflicts with it, say so, change nothing and suggest `/sync <branch>`. If there's no plan to build, say so and suggest `/spec NNN`.
- Fetch and check out the plan's branch, without asking. If the working tree has uncommitted changes, stop and tell the user.
- The plan lists the criteria and decisions its spec change touches by id, with where to work, the commands and a task checklist. Read their wording in the spec on its branch; the commit that added the plan is the spec change (`git log --diff-filter=A -1 --format=%h -- specs/plans/NNN-<change>.md`), and `git show <that commit> -- specs/` shows what changed.
- Read the component spec of each component the plan uses or changes (`specs/components/<name>.md`) and rely on its guarantees; use glossary terms from `specs/glossary.md` for names in code and tests.
- **Read `spec.md` fresh before each plan.** It is a living document and may have changed since the plan was written. If the plan and the spec disagree, the spec wins: tell the user and suggest `/spec NNN` to update the plan before you start it.

## For each unticked task in the plan's checklist, in order

1. **Red.** Write or change a test for the task's acceptance criterion, before the code. Run it. It must fail, and fail for the expected reason (not a typo or import error): for a function, class or module that doesn't exist yet, first add a stub with its signature that returns a wrong value or raises nothing, so the test fails on its assertion.
   One criterion usually needs several tests: one per example, boundary value or kind of bad input that proves it. You may write the tests of one criterion together. Name or tag each test with its criterion id (e.g. `test_ac3_rejects_empty_title`) so the spec's Implementation table can point to them. Edge cases need no criterion of their own if they follow from one the spec already has.
   If a new test passes at once, because earlier work already gave the behaviour, add no code for it. Read its assertion against the code: it must fail if the behaviour were removed. If it wouldn't, change the test.
2. **Green.** Write the smallest production change that makes it pass. Run the test, then the full suite.
   A task with no behaviour to test, such as a refactor under tests that already pass or a docs change, needs no new test: run the suite and say in plain words what the task changed.
3. **Refactor.** Clean up code and tests with the suite green. Run the suite again.
4. Run lint and typecheck, if configured in the constitution.
5. Tick the task in the plan's checklist (`- [ ]` to `- [x]`) with the Edit tool, not a script, and commit it with the tests and code, so a later session picks up from the ticked boxes. When the task fixes a line of `specs/findings.md` that the plan lists under **Fixes findings**, delete that line in the same commit. If you learned something that changes the spec, or the user tells you of one, or you'd have to go against one of its **Decisions**, don't edit the spec yourself: stop, tell the user, and suggest `/spec NNN <change>`.
6. **Open problems.** If you find a problem the plan doesn't cover (a bug, an edge case, a follow-up), don't fix it and don't drop it. Add its line to `specs/findings.md`, as `.claude/rules/specs.md` says, unless one there covers it, commit it with the task, and tell the user.
7. Say in one line that the task is done, and go on to the next without asking. Stop only on a problem these steps say to stop for: a suite that was already failing, a test you can't get to pass, or a criterion or decision in the way. Being asked to run through all tasks without stopping means not asking between them; it never overrides these stops, so don't finish the plan and leave the spec change as a finding: the work after the stop would be built on the criterion that is about to change. The user can interrupt at any time; the ticked and committed tasks are where the next session starts.

When every task is ticked and the plan's Definition of done holds:

1. **Independent review.** Ask the `acceptance-reviewer` agent to review the work. Give it the plan's path and the list of changed files, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. For each BLOCKER, fix it with its own red–green–refactor step, or, for an Implementation section that doesn't describe the code, by updating that section (see Rules); if it is outside the plan's scope or needs `/spec`, add a line to `specs/findings.md` instead (as in step 6 above). Then ask a new agent, started with the Agent tool and given the same things as the first: never a SendMessage to the one before, which would check only its own points. After two rounds, show the user each BLOCKER still open, and each one you fixed after the last round with its fix (no reviewer has checked it), and ask whether they accept it. Add each BLOCKER they accept to `specs/findings.md`, name it in the **Review** line as accepted, and go on to the record and the pull request: the user decides at the merge. If they don't accept one, stop and tell them what it needs. Apply the SUGGESTIONs you agree with and list the rest for the user. Name each one you apply after the last round in the **Review** line too, as the message below has it. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/acceptance-reviewer.md`, and say in the record that it wasn't independent.
2. Tick the remaining Definition-of-done boxes, with the Edit tool as for the tasks. Check that every box in the plan is ticked by searching it for `- [ ]` with the Grep tool, or with `grep -n -F -- '- [ ]' <plan>` where the session has none, not with a script; if one isn't, fix that first or tell the user why it can't be. Then commit the ticked plan, with any findings the review added (`Build NNN: tick the Definition of done`), before the record's `git rm`: `git rm` refuses a file with changes not committed, and the plan as finished is what `/retro` reads from the commit before the record.
3. **The record.** Make the last commit: it deletes the plan (`git rm specs/plans/NNN-<change>.md`) and its message is the record of the change, with the review result, which `/retro` reads from `git log`:

   ```
   Build NNN: <the plan's title>

   Review: <rounds> rounds, <verdict> (BLOCKERs: <for each, its rule: what it was, in a few words, and the round it was fixed in, "fixed after the last round, not re-reviewed", or "accepted">, or none; suggestions applied after the last round, not re-reviewed: <each, in a few words, or none>; suggestions left open: <or none>)
   Process: <tasks> tasks (<n> added: <each added task, or none>)
   Tests: <tests added or changed>
   Files: <files changed>
   Closes <issue> (only when the plan's **Fixes findings** names an issue: its id as the tracker links it, `#12` on GitHub or GitLab, `PROJ-12` on Jira)
   Plan: removed specs/plans/NNN-<change>.md
   ```

   Push the branch.
4. With pull requests: open the change's pull request, the way the constitution's **Pull requests** line says (on GitHub, `gh pr create`), titled like the plan, with the spec commit's message and then the record as its description, so a squash merge that uses the description keeps both. Write the description with the Write tool to a file outside the project (such as in the system's temp folder), copying the two messages as `git log` shows them, and pass it as a file (`gh pr create --title "<the plan's title>" --body-file <file>`), with no script. Never merge.
5. Without pull requests (the constitution's **Pull requests** line says none): after the commit and push in step 3, tell the user which branch to merge.
6. **Retro.** Run the retro of this change, in this session, as `/retro` says (`.claude/skills/retro/SKILL.md`): it asks the user two questions, has the `retro-reviewer` agent look back on the change unless it was a clean one, writes what the change taught in `specs/findings.md` and, once the user agrees, the constitution, and commits the retro on this branch, so it joins the pull request.

## Rules

- No production code without a failing test that requires it.
- Never weaken or delete a test to make it pass. If a test is wrong, say why and fix it as its own red step.
- If the suite was already failing before you started, stop and report it.
- In the plan, besides the ticks, you may add or split a task for a criterion or guarantee the plan already lists, such as a missing test, a test to change or the Implementation update. Mark it `(added)` after its ids, as in `- [ ] (AC3) (added) …`. Don't change the plan's criteria, decisions, scope or **Fixes findings**: they repeat the spec change, and changing them is `/spec`'s.
- In the specs, change only the **Implementation** section of the capability spec or of a component spec the plan uses, to describe the code as built, and commit it with the work. In `specs/findings.md`, add and delete lines as the steps above say. Leave the rest of each spec and the glossary as they are: if the code needs a criterion, guarantee, journey step or decision changed, stop and tell the user to run `/spec NNN`, which amends the plan on this branch. Don't file or edit issues. Commit only on the plan's branch; never merge it.
