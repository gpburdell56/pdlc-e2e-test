---
name: build
description: Work the open issues for a capability against the current version of its living spec using strict TDD (red, green, refactor), ticking each task in the issue's checklist and closing the issue when done. Use when the user runs /build.
disable-model-invocation: true
argument-hint: "[NNN] [issue]"
---

# /build — implement the current spec, test first

## Choose the work

- Capability: `specs/NNN-*/` if $ARGUMENTS starts with a number, otherwise the most recently changed capability folder (say which).
- Read `specs/constitution.md` for the test, lint and typecheck commands and the **Issue tracker**. If there is no issue tracker configured, prompt the user to choose one (as `/bootstrap` does) and record it in the constitution once they answer; there is no work to build until `/spec` has filed an issue.
- List the open issues labelled `spec:NNN-slug` (or `component:<name>`), oldest first (or the one given in $ARGUMENTS), skipping those labelled `finding`. Each issue is self-contained: its acceptance criteria, decisions, where to work, commands and a task checklist.
- Work on the issue's branch (its **Branch** line), as **Branches and pull requests** in `.claude/rules/pdlc.md` says: fetch and check it out, without asking. Its **Spec change** commit must be on it. If the issue has no branch (filed before branches were used), create `spec/NNN-<change>` from the default branch. If the working tree has uncommitted changes, stop and tell the user.
- Read the component spec of each component the issue uses or changes (`specs/components/<name>.md`) and rely on its guarantees; use glossary terms from `specs/glossary.md` for names in code and tests.
- **Read `spec.md` fresh before each issue.** It is a living document and may have changed since the issue was written. If the issue and the spec disagree, the spec wins: tell the user and suggest `/spec NNN` to update the issue before you start it.
- Before changing anything in the tracker, tell the user what you'll do (tick checklist items, comment on and close issues, file `finding` issues once they agree) and get one OK for this session.

## Reconcile first

Run the link checker: `python3 .claude/skills/spec/scripts/check_specs.py`. If it reports errors in the specs this issue depends on, don't fix specs yourself: tell the user and suggest `/spec`. WARN lines for code or test paths that this issue will create are expected.

Then compare the current spec with the code and tests:
- List acceptance criteria that have no passing test, and tests that assert behaviour the spec no longer wants.
- For each, check whether an open issue covers it. Where no open issue covers a gap, don't fix it here: tell the user and suggest `/spec NNN` to file the work. Closed issues stay closed; changes are fixed forward in new issues.
- Report what you found in a few lines, then continue.

## For each unticked task in the issue's checklist, in order

1. **Red.** Write or change a test for the task's acceptance criterion. Run it. It must fail, and fail for the expected reason (not a typo or import error). Show the failing output.
   One criterion usually needs several tests: one per example, boundary value or kind of bad input that proves it. Write them one at a time, each through its own red step. Name or tag each test with its criterion id (e.g. `test_ac3_rejects_empty_title`) so the spec's Implementation table can point to them. Edge cases need no criterion of their own if they follow from one the spec already has.
   If the new test passes at once (earlier work already gave the behaviour), don't skip it and don't add code for it: break the code temporarily (e.g. remove the behaviour the test covers), run the test to show it fails, then undo the change and show it passes again. Say which break you used.
2. **Green.** Write the smallest production change that makes it pass. Run the test, then the full suite.
3. **Refactor.** Clean up code and tests with the suite green. Run the suite again.
4. Run lint and typecheck, if configured in the constitution.
5. Tick the task in the issue's checklist (edit the issue body). If you learned something that changes the spec, or you'd have to go against one of its **Decisions**, don't edit the spec yourself: stop, comment on the issue, and suggest `/spec NNN <change>` to the user.
6. **Open problems.** If you find a problem the issue doesn't cover (a bug, an edge case, a follow-up), don't fix it and don't drop it. Draft an issue (title, what you saw, how to reproduce, the spec it came from) labelled `spec:NNN-slug` and `finding`, show it to the user and file it once they agree.
7. Tell the user the task is done and ask before starting the next one, unless they asked you to run through all tasks.

When every task is ticked and the issue's Definition of done holds:
1. **Independent review.** Ask the `acceptance-reviewer` agent to review the work. Give it the full issue text and the list of changed files, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. For each BLOCKER, fix it with its own red–green–refactor step; if it is outside the issue's scope, draft a `finding` issue instead (as in step 6 above). Then ask the agent again. After two rounds, stop and tell the user what is still open. Apply the SUGGESTIONs you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/acceptance-reviewer.md`, and say in the closing comment that it wasn't independent.
2. Post the closing comment: tests added, files changed, the review result (the verdict, what was fixed and the suggestions left open), and anything the issue asks the comment to say.
3. Tick the remaining Definition-of-done boxes, including the one for the closing comment.
4. Re-read the issue body and check that every box is ticked. If any isn't, fix that first or tell the user why it can't be.
5. Commit the tests and code on the branch and push it. Open one pull request for the branch with `gh pr create`: the title of the issue, a body with `Closes #N` and the closing comment's summary. For a stacked branch, base the pull request on the branch it stacks on. Leave the issue open: it closes when the user merges the pull request. Never merge.
6. Without pull requests (the constitution's **Pull requests** line says none): push the branch, close the issue yourself, and tell the user which branch to merge.

## Rules

- No production code without a failing test that requires it.
- Never weaken or delete a test to make it pass. If a test is wrong, say why and fix it as its own red step.
- If the suite was already failing before you started, stop and report it.
- Don't edit `spec.md`. Commit only on the issue's branch; never merge it.
- When the open issues for the capability are done and the definition of done holds (the base list in `.claude/rules/pdlc.md` plus the additions in the constitution), suggest `/retro NNN` once their pull requests are merged.
