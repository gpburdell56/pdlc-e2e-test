---
name: sync
description: Bring an open branch of a change (`spec/*` or `change/*`) up to date with the default branch when the two clash, in git or in meaning, by merging the default branch into it and combining what both changes mean, in specs, tests and code, so the user can merge it as it is; a clash that needs a new decision is made again as a new change, once the user agrees. Use when the user runs /sync, or when a branch no longer merges.
disable-model-invocation: true
argument-hint: "[branch]"
---

# /sync — bring an open branch up to date

A branch is `spec/*`, from `/spec` and `/build`, or `change/*`, from a one-step change (`.claude/rules/change.md`), which has no plan and no `Spec NNN:` or `Build NNN:` messages. Asked in plain words to bring a branch up to date, or to merge the default branch into it, follow these steps for that branch, or for the one you are on.

Read `.claude/rules/pdlc.md` first: the steps below rely on its rules, and it isn't loaded by itself.

Two changes made at the same time were each specified, built and reviewed without the other. This skill merges the default branch into one of them, on its own branch, so that the result does what both changes meant. Git compares lines; you compare meaning: a merge without conflicts can still be wrong. It combines two changes and decides nothing new: a new decision is a new change.

Run the commands as **Commands as the allow rules write them** in `.claude/rules/pdlc.md` says, and change files with Edit and Write. If a command is refused, don't get the same effect with another one: tell the user.

## Choose the branch

1. Run `git status --short`. With uncommitted changes, stop and tell the user. Note the branch you are on.
2. Run `git fetch --prune`, then `python3 .claude/skills/sync/scripts/open_branches.py`. It lists the open branches, and the signs that one needs a sync. It compares files, not meaning.
3. Take the branch in $ARGUMENTS, or else the one on its `NEXT` line. With neither, take the branches on its `READ` line, oldest first: they show no sign of a clash, but the default branch has moved since they left it, and two changes can clash through different files. Do steps 1 and 2 of **Understand both changes** for each, until one meets the default branch in a way that would go wrong if merged as it is, and go on with that one. For each other branch, say in one line what you compared and that it merges as it is, and change nothing. With no such line either, say so and stop. One merge per run: the other branches may read differently once the user has merged this one. If the script says the branch is replaced, stop and tell the user to delete it instead. A branch still *planned* is synced only when $ARGUMENTS names it, since someone may be building it.

## Understand both changes

Read before you merge, so that a stop leaves nothing half done. `<default>` is the remote's default branch, such as `origin/main`.

1. Find where they parted, `git merge-base <default> origin/<branch>`, and read each side's messages and changes since: `git log --format=%B <that commit>..<default>` and `git diff <that commit> <default>`, then the same for `origin/<branch>`. The `Spec NNN:` and `Build NNN:` messages, or a one-step change's own, say what each change is for.
2. List each place where the two meet, whether git sees a conflict there or not: the same criterion, guarantee, decision, glossary term, function or test; a component, function, command or stored data one side changed and the other uses; a rule one side set that the other's new behaviour must keep too; a value one side changed and the other wrote down as it was; a rule both sides moved or wrote.
   If they meet nowhere, there is nothing to combine: say so and leave the branch as it is, unless the user asked for the merge itself.
3. Settle each one:
   - **They fit together.** Each side changed a different thing, or only one side changed this one and the other carried its old value along (a File Name limit still written as 50 in the change that raised the Slug limit). Keep what each change set out to do.
   - **The branch's number is taken.** Give its capability the next free number, above every number on the default branch and in the open branches the script lists. Move the folder with `git mv`, then change the number in the spec's heading, links, glossary, plan, tests and its lines in `specs/findings.md`. The branch keeps its name, and its earlier commits the old number.
   - **Two components hold one rule.** If the default branch's component already guarantees all that the branch needs, use it and remove the branch's own. If a guarantee would have to change, stop (below).
   - **Both sides decided the same thing differently.** Two values, two behaviours or two definitions, each chosen on purpose. Ask the user, one question for each, with both sides, what each means for whoever uses it, and your recommendation. Never pick a side without asking.
4. **A new decision is a spec change.** When combining them needs a guarantee, criterion or decision that neither side has, don't merge, and change nothing on the branch. Tell the user what clashes, and give the `/spec` request, in full, that makes the branch's change again on top of the default branch: what it should do, which component it builds on and what changes there, and `replaces <branch>`, whose specs, tests and code it reuses. For a `change/*` branch, give the request in plain words instead: it is made again as a one-step change on a new branch, whose commit message has the line `Replaces <branch>`. Ask whether to redo it that way. If they agree, do it in this session: for a `change/*` branch, as `.claude/rules/change.md` says from the up-to-date default branch; for a `spec/*` one, switch to the default branch, pull it, and follow `.claude/skills/spec/SKILL.md` with that request as its $ARGUMENTS, which ends by offering `/build` as usual. If not, stop. Either way, tell them the old branch stays until they delete it, with its pull request, once the new one is built.

## Merge

1. `git switch <branch>`, then `git pull --ff-only`. If git says the branch is checked out in another worktree, someone is working on it: stop and say so.
2. `git merge --no-commit --no-ff <default>`.
3. Work down the order of authority: glossary, component specs, capability specs, then tests, then code. In each, make the result say what you settled above, in the files git merged by itself too. You may edit any part of a spec here, but only to combine the two changes: to keep both sides' changes, and to correct text that states the other side's old value. Keep every glossary entry both sides added; when two define one thing, that is a clash to settle. In `specs/findings.md`, keep the lines either side added, and leave out those either side deleted. On a planned branch, bring the plan's ids and paths in line as well.
4. **Tests.** Keep both sides' tests. Remove one only when the merged specs no longer hold what it proves, and name it in the commit. When the two changes together do something neither side tests, add a test whose expected result comes from the merged specs.
5. Run `python3 .claude/skills/spec/scripts/check_specs.py`, then the test, lint and typecheck commands from `specs/constitution.md`, even when git found no conflict. Fix what the merge broke. If a failure isn't the merge's, such as a suite that already fails on the default branch, stop as in step 7.
6. Ask the `acceptance-reviewer` agent to review the merge. Give it the branch, the default branch and the user's answers word for word, nothing else: don't pass on your reasoning. Fix each BLOCKER, then ask a new agent, started with the Agent tool, not a SendMessage to the first; two rounds at most. If the agent can't be started, do the review yourself from `.claude/agents/acceptance-reviewer.md`, and say in the commit that it wasn't independent.
7. If a BLOCKER is still open after two rounds, or something in the way turns up only now, run `git merge --abort`, and tell the user what is in the way. Nothing was committed or pushed.

## Commit

Add the files and commit the merge, with its message written to a file outside the project with the Write tool (`git commit -F <file>`). NNN is the capability's number now (for a branch that changes several, the first it changed). A problem left is a line in `specs/findings.md`, and one this merge fixes has its line deleted.

```
Sync NNN: merge <default branch> into <branch>

Merged in: <each change merged since, by its commit's subject>
Combined: <each place the two met: what was kept, and why; or "nothing met">
Asked: <each question, and the user's answer; or none>
Tests: <all pass, how many; each removed or added, and why>
Review: <rounds> rounds, <verdict> (BLOCKERs: <each, in a few words, and the round it was fixed in, or none>; suggestions left open: <or none>)
```

Push the branch (`git push`). Never push to the default branch, and never merge the branch into it: that is the user's. Then switch back to the branch you started on, and run `open_branches.py` again after `git fetch --prune`: the branch now reads "merges as it is".

Tell the user, in this order: that the branch (with its pull request, if it has one) is ready to merge, or on a planned branch to build; each place the two changes met and what you kept; each answer of theirs you used; tests removed; the other branches that still need a sync; and those on the `READ` line, which this run didn't compare: the next `/sync`, after the user's merge, does.

## Unattended runs

When nobody can answer, as in a loop or a scheduled run, a question is a stop: change nothing, start no `/spec`, and report the question with your recommendation, or the `/spec` request. Then go on to the next built branch the script says needs a sync, so one clash waiting for the user doesn't hold up the others, then to those on its `READ` line, and end the run after one merge. Don't read the same branch or report the same clash again until it or the default branch has moved.
