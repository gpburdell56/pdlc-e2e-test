---
name: build
description: Work the open issues for a capability against the current version of its living spec using strict TDD (red, green, refactor), ticking each task in the issue's checklist and opening a pull request that closes the issue on merge. Use when the user runs /build.
disable-model-invocation: true
argument-hint: "[NNN] [issue]"
---

# /build — implement the current spec, test first

## Choose the work

- Capability: `specs/NNN-*/` if $ARGUMENTS starts with a number, otherwise the most recently changed capability folder (say which).
- Read `specs/constitution.md` for the test, lint and typecheck commands and the **Issue tracker**. If there is no issue tracker configured, ask the user to run `/bootstrap` again to choose one; there is no work to build until `/spec` has filed an issue.
- List the open issues labelled `spec:NNN-slug` (or `component:<name>`), oldest first (or the one given in $ARGUMENTS), skipping those labelled `finding` and any issue whose branch already has an open pull request (`gh pr list --head <branch>`): that work waits for the user's merge. Each issue is self-contained: its acceptance criteria, decisions, where to work, commands and a task checklist.
- Work on the issue's branch (its **Branch** line), as **Branches and pull requests** in `.claude/rules/pdlc.md` says: fetch and check it out, without asking. If the working tree has uncommitted changes, stop and tell the user. If the branch no longer exists, or doesn't contain the **Spec change** commit, stop and suggest `/spec NNN` to put the spec change back on a branch. If the issue has no **Branch** line (filed before branches were used), create `spec/NNN-<change>` from the default branch.
- If the issue's **Stacks on** line names a branch, build in stack order: if that branch's issue isn't built yet, build it first. Then rebase this branch onto it, or onto the default branch once it has merged, and force-push with `--force-with-lease`.
- Read the component spec of each component the issue uses or changes (`specs/components/<name>.md`) and rely on its guarantees; use glossary terms from `specs/glossary.md` for names in code and tests.
- **Read `spec.md` fresh before each issue.** It is a living document and may have changed since the issue was written. If the issue and the spec disagree, the spec wins: tell the user and suggest `/spec NNN` to update the issue before you start it.
- Before changing anything in the tracker, tell the user what you'll do (tick checklist items, comment on issues, file `finding` issues once they agree) and get one OK for this session.

## Reconcile first

Run the link checker: `python3 .claude/skills/spec/scripts/check_specs.py`. If it reports errors in the specs this issue depends on, don't fix specs yourself: tell the user and suggest `/spec`. WARN lines for code or test paths that this issue will create are expected.

Then compare the current spec with the code and tests:
- List acceptance criteria that have no passing test, and tests that assert behaviour the spec no longer wants.
- For each, check whether an open issue covers it. Where no open issue covers a gap, don't fix it here: tell the user and suggest `/spec NNN` to file the work. Closed issues stay closed; changes are fixed forward in new issues.
- Report what you found in a few lines, then continue.

## For each unticked task in the issue's checklist, in order

1. **Red.** Write or change a test for the task's acceptance criterion. Run it. It must fail, and fail for the expected reason (not a typo or import error). Show the failing output.
   One criterion usually needs several tests: one per example, boundary value or kind of bad input that proves it. Write them one at a time, each through its own red step. Name or tag each test with its criterion id (e.g. `test_ac3_rejects_empty_title`) so the spec's Implementation table can point to them. Edge cases need no criterion of their own if they follow from one the spec already has.
   If the new test passes at once (earlier work already gave the behaviour), don't skip it and don't add code for it: break the code temporarily (e.g. remove the behaviour the test covers), run the test to show it fails, then undo the change and show it passes again. Say which break you used. A break can make the code loop forever, so run that test under a timeout (e.g. `timeout 60 <test command>`, or the test framework's own timeout); a hang counts as failing. Restore the code even if the run hangs or errors, then run the test again from a clean start (no cached build of the broken code) to show the restore took.
2. **Green.** Write the smallest production change that makes it pass. Run the test, then the full suite.
3. **Refactor.** Clean up code and tests with the suite green. Run the suite again.
4. Run lint and typecheck, if configured in the constitution.
5. Tick the task in the issue's checklist (edit the issue body). If you learned something that changes the spec, or you'd have to go against one of its **Decisions**, don't edit the spec yourself: stop, comment on the issue, and suggest `/spec NNN <change>` to the user.
6. **Open problems.** If you find a problem the issue doesn't cover (a bug, an edge case, a follow-up), don't fix it and don't drop it. Draft an issue (title, what you saw, how to reproduce, the spec it came from) labelled `spec:NNN-slug` and `finding`, show it to the user and file it once they agree.
7. Tell the user the task is done and ask before starting the next one, unless they asked you to run through all tasks.

When every task is ticked and the issue's Definition of done holds:
1. **Independent review.** Ask the `acceptance-reviewer` agent to review the work. Give it the full issue text and the list of changed files, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. For each BLOCKER, fix it with its own red–green–refactor step; if it is outside the issue's scope, draft a `finding` issue instead (as in step 6 above). Then ask the agent again. After two rounds, stop and tell the user what is still open. Apply the SUGGESTIONs you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/acceptance-reviewer.md`, and say in the closing comment that it wasn't independent.
2. Post the closing comment: tests added, files changed, the review result (the verdict, what was fixed and the suggestions left open), and anything the issue asks the comment to say.
3. Tick the remaining Definition-of-done boxes, including the one for the closing comment, but not the pull-request box yet.
4. Commit the tests and code on the branch and push it.
5. With pull requests: open one pull request for the branch with `gh pr create`: the title of the issue, and a body with `Closes #N`, `Closes #<finding>` for each `finding` issue this work fixes, and the closing comment's summary. For a stacked branch, base it on the **Stacks on** branch (or the default branch once that has merged), and start its body with "Merge after #<that branch's pull request>" (or "Merge after the pull request for `<that branch>`" if it has none yet). Then tick the pull-request box. Leave the issue open: it closes when the user merges the pull request. Never merge.
6. Without pull requests (the constitution's **Pull requests** line says none): after the commit and push in step 4, close the issue and the `finding` issues it fixes yourself, and tell the user which branch to merge.
7. Re-read the issue body and check that every box is ticked (the pull-request box only with pull requests). If any isn't, fix that first or tell the user why it can't be.

## Rules

- No production code without a failing test that requires it.
- Never weaken or delete a test to make it pass. If a test is wrong, say why and fix it as its own red step.
- If the suite was already failing before you started, stop and report it.
- Don't edit `spec.md`. Commit only on the issue's branch; never merge it.
- When the open issues for the capability are done and the definition of done holds (the base list in `.claude/rules/pdlc.md` plus the additions in the constitution), suggest `/retro NNN` once their pull requests are merged.
