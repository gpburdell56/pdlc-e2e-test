---
name: build
description: Build a planned spec change test first (red, green, refactor) from its plan in specs/plans/ on the spec branch, ticking the plan's checklist, then record what was done in the last commit (which deletes the plan) and open its pull request. Use when the user runs /build.
disable-model-invocation: true
argument-hint: "[NNN] [branch]"
---

# /build — implement the current spec, test first

## Choose the work

- Capability: `specs/NNN-*/` if $ARGUMENTS starts with a number, otherwise the most recently changed capability folder (say which).
- Read `specs/constitution.md` for the test, lint and typecheck commands.
- Find the plans to build: the unmerged `spec/NNN-*` branches for the capability, found as **Branches and pull requests** in `.claude/rules/pdlc.md` says, or the branch given in $ARGUMENTS. Skip a branch without a plan. If there's no plan to build, say so and suggest `/spec NNN`.
- Fetch and check out the plan's branch, without asking. If the working tree has uncommitted changes, stop and tell the user.
- The plan lists the criteria and decisions its spec change touches by id, with where to work, the commands and a task checklist. Read their wording in the spec on its branch; the commit that added the plan is the spec change (`git log --diff-filter=A -1 --format=%h -- specs/plans/NNN-<change>.md`), and `git show <that commit> -- specs/` shows what changed.
- Read the component spec of each component the plan uses or changes (`specs/components/<name>.md`) and rely on its guarantees; use glossary terms from `specs/glossary.md` for names in code and tests.
- **Read `spec.md` fresh before each plan.** It is a living document and may have changed since the plan was written. If the plan and the spec disagree, the spec wins: tell the user and suggest `/spec NNN` to update the plan before you start it.

## For each unticked task in the plan's checklist, in order

1. **Red.** Write or change a test for the task's acceptance criterion. Run it. It must fail, and fail for the expected reason (not a typo or import error): for a function, class or module that doesn't exist yet, first add a stub with its signature that returns a wrong value or raises nothing, so the test fails on its assertion. Show the failing output, then add a line under the task in the plan with the Edit tool, such as `Red: (AC3) test_ac3_rejects_empty_title fails: no ValueError raised` (the criterion id, the test, why it fails), as a list item (`  - Red: …`). Add it before you change production code for the test, also when running through all tasks without stopping: the plan is where the record reads it, and a test with no `Red:` line there counts as never seen failing. One line per test or group of tests, with nothing after it; you needn't repeat it in chat.
   One criterion usually needs several tests: one per example, boundary value or kind of bad input that proves it. Write them one at a time, each through its own red step. If you write several tests of one criterion together, run them, see each fail before any code, and write one `Red:` line for them, such as `Red: (AC3) 3 test_ac3_* tests fail: no ValueError raised`. Name or tag each test with its criterion id (e.g. `test_ac3_rejects_empty_title`) so the spec's Implementation table can point to them. Edge cases need no criterion of their own if they follow from one the spec already has.
   If the new test passes at once (earlier work already gave the behaviour), don't skip it and don't add code for it: see it fail another way. Break the code temporarily (remove the behaviour the test covers), run the test to show it fails, then undo the break and show it passes again. Do all three in one command, without a script of your own: `python3 .claude/skills/build/scripts/break_run.py <file> '<old text>' '<new text>' -- <test command for that test>`. It replaces the old text, which must occur once in the file, runs the test under a timeout (a hang counts as failing; `--timeout` changes the 60 seconds), and restores the file whatever happens. For a break of several lines, add `-e` and write each new line as `\n` in the old and new text. `BROKEN` means the break made the test fail. Then run the test again with the test command to show the restore took. Add its line under the task in the plan, with the earlier work and the break, such as `Red: (AC3) test_ac3_rejects_blank_title passed at once — AC2's check covers it; fails with that check removed`. If no break makes it fail, the test proves nothing: change it until one does.
2. **Green.** Write the smallest production change that makes it pass. Run the test, then the full suite, and add a line under the task in the plan, such as `Green: (AC3) test_ac3_rejects_empty_title`. Name the same tests as their `Red:` line, one by one or as `3 test_ac3_* tests`, with nothing after them.
   A task with no behaviour to test, such as a refactor under tests that already pass or a docs change, has no `Red:` or `Green:` line: run the suite and say in plain words what the task changed.
3. **Refactor.** Clean up code and tests with the suite green. Run the suite again.
4. Run lint and typecheck, if configured in the constitution.
5. Tick the task in the plan's checklist (`- [ ]` to `- [x]`) with the Edit tool, not a script, and commit it with the tests and code, so a later session picks up from the ticked boxes. If you learned something that changes the spec, or you'd have to go against one of its **Decisions**, don't edit the spec yourself: stop, tell the user, and suggest `/spec NNN <change>`.
6. **Open problems.** If you find a problem the plan doesn't cover (a bug, an edge case, a follow-up, or an instruction of the package that didn't fit the work), don't fix it and don't drop it. Say so on its own line, `Finding: <what you saw> — <how to reproduce>`, and keep it for the record. `/retro` files the round's findings.
7. Say in one line that the task is done, and go on to the next without asking. Stop only on a problem these steps say to stop for: a suite that was already failing, a test you can't get to fail or pass, or a criterion or decision in the way. The user can interrupt at any time; the ticked and committed tasks are where the next session starts.

When every task is ticked and the plan's Definition of done holds, run `python3 .claude/skills/spec/scripts/check_specs.py --test-first specs/plans/NNN-<change>.md`. It counts the plan's `Red:` and `Green:` lines and lists the tests not seen failing first. Paste what it prints into the record as it is, rather than counting yourself; don't write a `Red:` line after the fact.
1. **Independent review.** Ask the `acceptance-reviewer` agent to review the work. Give it the plan's path and the list of changed files, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. For each BLOCKER, fix it with its own red–green–refactor step, or, for an Implementation section that doesn't describe the code, by updating that section (see Rules); if it is outside the plan's scope or needs `/spec`, write a `Finding:` line instead (as in step 6 above). Then ask the agent again. After two rounds, show the user each BLOCKER still open and ask whether they accept it. Write each BLOCKER they accept as a `Finding:` line for the record, name it in the **Review** line, and go on to the record and the pull request: the user decides at the merge. If they don't accept one, stop and tell them what it needs. Apply the SUGGESTIONs you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/acceptance-reviewer.md`, and say in the record that it wasn't independent.
2. Tick the remaining Definition-of-done boxes, with the Edit tool as for the tasks. Check that every box in the plan is ticked by searching it with Grep for `- [ ]`, not with a script; if one isn't, fix that first or tell the user why it can't be. Then commit the ticked plan (`Build NNN: tick the Definition of done`) before the record's `git rm`: `git rm` refuses a file with changes not committed, and the plan as finished is what `/retro` reads from the commit before the record.
3. **The record.** Make the last commit: it deletes the plan (`git rm specs/plans/NNN-<change>.md`) and its message is the record of the change, with the review result, which `/retro` reads from `git log`:

   ```
   Build NNN: <the plan's title>

   Review: <rounds> rounds, <verdict> (BLOCKERs: <rules, or none>; suggestions left open: <or none>)
   Process: <tasks> tasks (<n> added: <each added task, or none>)
   <the lines --test-first printed>
   Tests: <tests added or changed>
   Files: <files changed>
   Findings:
   - <one per Finding: line, or none>
   Closes <item> (one line for each item under the plan's **Fixes findings**: its id as the tracker links it, `#12` on GitHub or GitLab, `PROJ-12` on Jira, or for one never filed its text as the retro wrote it)
   Plan: removed specs/plans/NNN-<change>.md
   ```

   Push the branch.
4. With pull requests: open the change's pull request, the way the constitution's **Pull requests** line says (on GitHub, `gh pr create`), titled like the plan, with the spec commit's message and then the record as its description, so a squash merge that uses the description keeps both. Never merge.
5. Without pull requests (the constitution's **Pull requests** line says none): after the commit and push in step 3, tell the user which branch to merge.
6. **Retro.** Run the retro of this change, in this session, as `/retro` says (`.claude/skills/retro/SKILL.md`): it asks the user two questions, has the `retro-reviewer` agent look back on the change, files its findings once the user agrees, and commits the retro on this branch, so it joins the pull request.

## Rules

- No production code without a failing test that requires it.
- Never weaken or delete a test to make it pass. If a test is wrong, say why and fix it as its own red step.
- If the suite was already failing before you started, stop and report it.
- In the plan, besides the `Red:` and `Green:` lines and the ticks, you may add or split a task for a criterion or guarantee the plan already lists, such as a missing test, a test to change or the Implementation update. Mark it `(added)` after its ids, as in `- [ ] (AC3) (added) …`. Don't change the plan's criteria, decisions, size, scope or findings: they repeat the spec change, and changing them is `/spec`'s.
- In the specs, change only the **Implementation** section of the capability spec or of a component spec the plan uses, to describe the code as built, and commit it with the work. Leave the rest of each spec and the glossary as they are: if the code needs a criterion, guarantee, journey step or decision changed, stop and tell the user to run `/spec NNN`, which amends the plan on this branch. Don't file or edit issues. Commit only on the plan's branch; never merge it.
