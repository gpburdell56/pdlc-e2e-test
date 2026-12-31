---
name: sync
description: Bring an open branch of a change (`spec/*` or `change/*`) up to date with the default branch when the two clash, in git or in meaning, by merging the default branch into it and combining what both changes mean, in specs, tests and code, so the user can merge it as it is; a clash that needs a new decision is made again as a new change, once the user agrees. Use when the user runs /sync, or when a branch no longer merges.
disable-model-invocation: true
argument-hint: "[branch]"
---

# /sync — bring an open branch up to date

What the user typed after `/sync`, called "the request" below; empty means they typed nothing. If it shows a literal placeholder, you opened this file yourself: the request is then what the user, or the skill that sent you here, asked for.

<request>
$ARGUMENTS
</request>

Two changes made at the same time were each built and reviewed without the other. Merge the default branch into one of them, on its own branch, so that the result does what both meant. Git compares lines; you compare meaning: a merge without conflicts can still be wrong. Decide nothing new here: a new decision is a new change.

A branch is `spec/*`, from `/spec` and `/build`, or `change/*`, from a one-step change. Asked in plain words for a merge, follow these steps for the branch named, or the one you are on. Write commands as **Commands** in `.claude/rules/change.md` says; if one is refused, tell the user instead of getting the same effect another way.

## Choose the branch

1. With uncommitted changes (`git status --short`), stop and say so. Note the branch you are on.
2. Run `git fetch --prune`, then `python3 .claude/skills/sync/scripts/open_branches.py`: it lists the open branches and what in their files points at a clash.
3. Take the branch in the request, or else the one on the `NEXT` line. With neither, compare each branch on the `READ` line, oldest first, as the next section says, until one clashes; say in one line for each other what you compared and that it merges as it is, and leave it. With none left, say so and stop. A replaced branch is the user's to delete. Sync a *planned* one only when the request names it.

One merge per run: the user's merge of this branch changes how the others read.

## Compare the two changes

Do this before you merge, so that a stop leaves nothing half done. `<default>` is the remote's default branch, such as `origin/main`. Without a remote, it is the local one, `origin/<branch>` is `<branch>`, and you skip each fetch, pull and push.

1. From `git merge-base <default> origin/<branch>`, read each side's messages (`git log --format=%B <base>..<side>`) and changes (`git diff <base> <side>`).
2. List each place where they meet, whether git sees a conflict or not: something both changed, something one changed and the other uses or wrote down as it was, a rule one set that the other's new behaviour must keep. If they meet nowhere, say so and leave the branch, unless the user asked for the merge itself.
3. Settle each:
   - **They fit together:** keep what each change set out to do. A side that only carried the other's old value along didn't decide it.
   - **The capability number is taken:** give the branch's capability the next number free on the default branch and every open branch. `git mv` the folder and change the number wherever it is written, `specs/findings.md` included. The branch keeps its name.
   - **Two components hold one rule:** if the default branch's guarantees all that the branch needs, use it and remove the other.
   - **Both decided the same thing differently, on purpose:** ask the user, one question each, with both sides, what each means for whoever uses it, and your recommendation. Never pick a side yourself.
   - **It needs a guarantee, criterion or decision that neither side has:** don't merge. Tell the user what clashes and ask whether to make the branch's change again on top of the default branch. Give the full text of the new change, reusing the old branch's specs, tests and code. With their yes, do it in this session from the up-to-date default branch: for `spec/*`, follow `.claude/skills/spec/SKILL.md` with that text and `replaces <branch>` as its request; for `change/*`, follow `.claude/rules/change.md`, with the line `Replaces <branch>` in the commit message. The old branch is the user's to delete once the new one is built.

## Merge

1. `git switch <branch>` and `git pull --ff-only`. If it is checked out in another worktree, someone is working on it: stop.
2. `git merge --no-commit --no-ff <default>`.
3. Make the files say what you settled, also those git merged by itself: glossary, components, capability specs, tests, then code, and the plan on a planned branch. Edit specs only to combine the two changes. In `specs/findings.md`, keep the lines either side added and leave out those either side deleted.
4. Keep both sides' tests, except one whose behaviour the merged specs no longer hold. Add a test for what the two changes do together that neither side tests.
5. Run `python3 .claude/skills/spec/scripts/check_specs.py` and the constitution's test, lint and typecheck commands, and fix what the merge broke.
6. Ask the `acceptance-reviewer` agent to review the merge. Give it only the branch, the default branch and the user's answers word for word. Fix each BLOCKER, then ask a new agent, never the first by SendMessage; two rounds at most. If it can't be started, review it yourself from `.claude/agents/acceptance-reviewer.md` and say in the commit that it wasn't independent.
7. If a BLOCKER is still open, a test fails for a reason that isn't the merge's, or a new question turns up, run `git merge --abort` and tell the user what is in the way.

## Commit and hand over

Commit with `git commit -F <file>`, the message written outside the project with the Write tool. NNN is the capability's number, the first if there are several.

```
Sync NNN: merge <default branch> into <branch>

Combined: <each place the two met: what was kept, and why; or "nothing met">
Asked: <each question, and the user's answer; or none>
Tests: <all pass, how many; each removed or added, and why>
Review: <rounds> rounds, <verdict> (BLOCKERs: <each, and the round it was fixed in, or none>; suggestions left open: <each, in a few words, and why, or none>)
```

`git push`, then switch back to the branch you started on. Never push to the default branch or merge into it. Tell the user that the branch is ready to merge (or, if planned, to build), what the commit message says, and which other branches the script listed under a sync or `READ`.

## Unattended runs

When nobody can answer, a question is a stop for that branch: change nothing on it, start no new change, and report the question with your recommendation. Go on to the next built branch that needs a sync, then those on the `READ` line, and end after one merge. Don't take up the same branch again until it or the default branch has moved.
