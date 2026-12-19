---
name: build
description: Build a planned spec change test first (red, green, refactor) from its plan in specs/plans/ on the spec branch, ticking the plan's checklist, then record what was done in the last commit (which deletes the plan) and mark the draft pull request ready. Use when the user runs /build.
disable-model-invocation: true
argument-hint: "[NNN] [branch]"
---

# /build — implement the current spec, test first

## Choose the work

- Capability: `specs/NNN-*/` if $ARGUMENTS starts with a number, otherwise the most recently changed capability folder (say which).
- Read `specs/constitution.md` for the test, lint and typecheck commands.
- Find the plans to build: run `git fetch --prune` and list the unmerged `spec/NNN-*` branches for the capability (`git branch -r --no-merged origin/<default branch> --list 'origin/spec/NNN-*'`), or take the branch given in $ARGUMENTS. The plan of branch `spec/NNN-<change>` is `specs/plans/NNN-<change>.md` on it. A branch without a plan has been built (or was a wording change): skip it. A plan with no tasks is an idea `/spec` hasn't planned yet: skip it too. If there's no plan to build, say so and suggest `/spec NNN`.
- Build the oldest first, in stack order: if a plan's **Stacks on** line names a branch whose plan still exists, build that one first. Then rebase this branch onto it, or onto the default branch once it has merged, and force-push with `--force-with-lease`. If the base has merged, update the draft pull request to target the default branch and drop its "Merge after" line.
- Work on the plan's branch, as **Branches and pull requests** in `.claude/rules/pdlc.md` says: fetch and check it out, without asking. If the working tree has uncommitted changes, stop and tell the user.
- The plan lists the criteria and decisions its spec change touches by id, with where to work, the commands and a task checklist. Read their wording in the spec on its branch; the commit that added the plan is the spec change (`git log --diff-filter=A -1 --format=%h -- specs/plans/NNN-<change>.md`), and `git show <that commit> -- specs/` shows what changed.
- Read the component spec of each component the plan uses or changes (`specs/components/<name>.md`) and rely on its guarantees; use glossary terms from `specs/glossary.md` for names in code and tests.
- **Read `spec.md` fresh before each plan.** It is a living document and may have changed since the plan was written. If the plan and the spec disagree, the spec wins: tell the user and suggest `/spec NNN` to update the plan before you start it.

## Reconcile first

Run the link checker: `python3 .claude/skills/spec/scripts/check_specs.py`. If it reports errors in the specs this plan depends on, don't fix specs yourself: tell the user and suggest `/spec`. WARN lines for code or test paths that this plan will create are expected.

Then compare the current spec with the code and tests:
- List acceptance criteria that have no passing test, and tests that assert behaviour the spec no longer wants.
- For each, check whether this plan or another unmerged plan covers it. Where no plan covers a gap, don't fix it here: tell the user and suggest `/spec NNN` to plan the work. Merged changes stay merged; changes are fixed forward in new spec changes.
- Report what you found in a few lines, then continue.

## For each unticked task in the plan's checklist, in order

1. **Red.** Write or change a test for the task's acceptance criterion. Run it. It must fail, and fail for the expected reason (not a typo or import error). Show the failing output, then say so on its own line, such as `Red: (AC3) test_ac3_rejects_empty_title fails: no ValueError raised` (the criterion id, the test, why it fails).
   One criterion usually needs several tests: one per example, boundary value or kind of bad input that proves it. Write them one at a time, each through its own red step. Name or tag each test with its criterion id (e.g. `test_ac3_rejects_empty_title`) so the spec's Implementation table can point to them. Edge cases need no criterion of their own if they follow from one the spec already has.
   If the new test passes at once (earlier work already gave the behaviour), don't skip it and don't add code for it: keep the test, say so on its own line, such as `Red: (AC3) test_ac3_rejects_blank_title passed at once — AC2's check covers it`, and go on. Don't change the code to watch it fail: the acceptance-reviewer checks that every test would fail without its behaviour.
2. **Green.** Write the smallest production change that makes it pass. Run the test, then the full suite, and say so on its own line, such as `Green: (AC3) test_ac3_rejects_empty_title`.
3. **Refactor.** Clean up code and tests with the suite green. Run the suite again.
4. Run lint and typecheck, if configured in the constitution.
5. Tick the task in the plan's checklist (`- [ ]` to `- [x]`) with the Edit tool, not a script, and commit it with the tests and code, so a later session picks up from the ticked boxes. If you learned something that changes the spec, or you'd have to go against one of its **Decisions**, don't edit the spec yourself: stop, tell the user, and suggest `/spec NNN <change>`.
6. **Open problems.** If you find a problem the plan doesn't cover (a bug, an edge case, a follow-up), don't fix it and don't drop it. Say so on its own line, `Finding: <what you saw> — <how to reproduce>`, and keep it for the record. `/retro` files the round's findings.
7. Tell the user the task is done and ask before starting the next one, unless they asked you to run through all tasks.

When every task is ticked and the plan's Definition of done holds:
1. **Independent review.** Ask the `acceptance-reviewer` agent to review the work. Give it the plan's path and the list of changed files, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. For each BLOCKER, fix it with its own red–green–refactor step; if it is outside the plan's scope, write a `Finding:` line instead (as in step 6 above). Then ask the agent again. After two rounds, stop and tell the user what is still open. Apply the SUGGESTIONs you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/acceptance-reviewer.md`, and say in the record that it wasn't independent.
2. Tick the remaining Definition-of-done boxes, with the Edit tool as for the tasks. Check that every box in the plan is ticked; if one isn't, fix that first or tell the user why it can't be.
3. **The record.** Make the last commit: it deletes the plan (`git rm specs/plans/NNN-<change>.md`) and its message is the record of the change, with the review result, which `/retro` reads from `git log`:

   ```
   Build NNN: <the plan's title>

   Review: <rounds> rounds, <verdict> (BLOCKERs: <rules, or none>; suggestions left open: <or none>)
   Process: <tasks> tasks; <k> of <n> tests seen failing first (<m> passed at once); <w> workarounds
   Tests: <tests added or changed>
   Files: <files changed>
   Workarounds: <one per line, as noted (see Rules), or none>
   Findings:
   - <one per Finding: line, or none>
   Closes #<finding> (one line for each finding the plan fixes)
   Plan: removed specs/plans/NNN-<change>.md
   ```

   Push the branch.
4. With pull requests: the branch already has the draft pull request `/spec` opened. Add the record to its description below what `/spec` wrote (keep a "Merge after #N" first line only while the branch still stacks), so a squash merge that uses the description keeps both, then mark it ready with `gh pr ready`. Write the link on its own line, `Pull request: <link>`. If it has no pull request (a plan from before drafts were used), open one with `gh pr create`. Never merge.
5. Without pull requests (the constitution's **Pull requests** line says none): after the commit and push in step 3, tell the user which branch to merge.

## Rules

- No production code without a failing test that requires it.
- Never weaken or delete a test to make it pass. If a test is wrong, say why and fix it as its own red step.
- If the suite was already failing before you started, stop and report it.
- Note each workaround when it happens, not from memory at the end: a command that was refused or needed the user's approval, a one-off script you wrote to get past something the skills, their scripts or the permission rules don't cover, or an instruction here that didn't fit the work. Write each on its own line, `Workaround: <what you needed> → <what you did instead>`. They go in the record, where `/retro` reads them.
- Don't edit `spec.md`, and don't file or edit issues. Commit only on the plan's branch; never merge it.
- When the planned changes for the capability are built and the definition of done holds (the base list in `.claude/rules/pdlc.md` plus the additions in the constitution), suggest `/retro NNN` once their pull requests are merged.
