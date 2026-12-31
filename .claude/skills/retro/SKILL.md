---
name: retro
description: Run the retrospective of one change once it is built, before it merges, write the open problems it finds in specs/findings.md and the lessons the user approves in the constitution, and commit the retro on the change's branch. /build runs it as its last step; use it when the user runs /retro.
disable-model-invocation: true
argument-hint: "[NNN or branch]"
---

# /retro — learn from each change

What the user typed after `/retro`, called "the request" below; empty means they typed nothing. If it shows a literal placeholder, you opened this file yourself: the request is then what the user, or the skill that sent you here, asked for.

<request>
$ARGUMENTS
</request>

Read `.claude/rules/pdlc.md` first: the steps below rely on its rules, and it isn't loaded by itself.

A retro looks back on one change, on its branch, once `/build` has written its record: `/build` runs these steps as its last one, in the same session. Run on its own, `/retro NNN` works on the capability's open `spec/NNN-*` branch whose plan `/build` has removed, or on the branch given in the request. If there's none, say so: a change is ready for its retro once `/build` has written its record.

A retro is about this project: problems still open, which go in `specs/findings.md`, and lessons for its constitution. It isn't about the skills and rules of the package.

## 1. Ask

Ask the user two questions: what went well, and what was painful. They may skip them; then the answers are "not answered". Keep their words.

Then read the change's records (`git log --format='%h %s%n%b' origin/<default branch>..HEAD`; without a remote, `<default branch>..HEAD`), which settle how much to look at.

**A clean change gets a short retro.** When both of these hold, skip steps 2 and 3, run no agent, and commit the short form in step 4:
- The **Review** line, and the **Spec review** line of every `/spec` commit, say `BLOCKERs: none`.
- The user had nothing to add: they named nothing painful and nothing to look into, or didn't answer.

If either doesn't hold, or you can't tell, do the full retro: go on with step 2. A problem the change left in `specs/findings.md` is no reason for one: it is written down already.

## 2. Review

Ask the `retro-reviewer` agent for the retro. Give it the branch, the pull request's link (or "none"), the plan's path and the commit that removed it, and the user's answers word for word, nothing else: it reads the records, the specs, the findings file and the earlier retros itself, and you don't pass on your reasoning, so its retro isn't anchored on yours. If the agent can't be started, do the retro yourself from `.claude/agents/retro-reviewer.md`, and say in the retro that it wasn't independent.

## 3. Act on it

- **Each FINDING** the agent reported gets its line in `specs/findings.md`, in the form `.claude/rules/specs.md` gives, unless a line there already covers it. Don't ask first: the user sees the file in the change they merge. Tell them each line you add.
- **Each PROPOSAL** is a lesson for `specs/constitution.md`. Show the user all of them in one list, each with its diff, and ask once, for each: **add**, **not now**, or **no**. Write in the constitution only what they answer **add** to, as shown. One not answered, as in a run with no one to answer, is not now.

Change nothing else: not a `spec.md`, the glossary, `CLAUDE.md` or `.claude/`.

## 4. Commit

Write the retro from [assets/retro-template.md](assets/retro-template.md), with the agent's text for each part, without the template's comments, and one line under **Lessons** for each proposal: `Added: <lesson>`, or `Not now: <lesson>`, with its diff in a few words, which the next retros of this capability read. One the user said no to gets no line. For a short retro, write the template's short form instead, with its `Short retro: …` line as it is.

Commit it on the change's branch as the message of the `Retro NNN: <the plan's title>` commit, written to a file outside the project with the Write tool, with the changes to `specs/findings.md` and `specs/constitution.md`, or with no files when there are none (`git commit --allow-empty -F <file>`), and push. It is one of the pull request's commits, so the user reviews it before merging. Never merge.
