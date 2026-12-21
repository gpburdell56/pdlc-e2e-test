---
name: retro
description: Run the retrospective of one change once it is built, before it merges, file the findings and proposals the user chooses, and commit the retro as the message of a commit on its branch. /build runs it as its last step; use it when the user runs /retro.
disable-model-invocation: true
argument-hint: "[NNN or branch]"
---

# /retro — learn from each change

A retro looks back on one change, on its branch, once `/build` has written its record: `/build` runs these steps as its last one, in the same session. Run on its own, `/retro NNN` works on the capability's open `spec/NNN-*` branch whose plan `/build` has removed, or on the branch given in $ARGUMENTS. If there's none, say so: a change is ready for its retro once `/build` has written its record.

## 1. Ask

Ask the user two questions: what went well, and what was painful. They may skip them; then the answers are "not answered". Keep their words. These are the only questions before the list in step 3.

## 2. Review

List what is open and what was dismissed: `python3 .claude/skills/spec/scripts/open_items.py <NNN-slug> --package`, and for each component the change used, `python3 .claude/skills/spec/scripts/open_items.py component <name>`. It reads the earlier retros' Decisions lines and the `Closes` lines from git, the same with any tracker or none, and doesn't read the tracker. Ask the `retro-reviewer` agent for the retro. Give it the branch, the plan's path and the commit that removed it, the user's answers word for word, and the script's output, nothing else: it reads the records, the specs, the earlier retros and the session counts itself, and you don't pass on your reasoning, so its retro isn't anchored on yours. If the agent can't be started, do the retro yourself from `.claude/agents/retro-reviewer.md`, and say in the retro that it wasn't independent.

## 3. Decide, once

Show the user one list: each FINDING and each PROPOSAL the agent reported, a proposal with its diff. Ask once, for each: **file**, **not now**, or **no** with a reason. An item not answered, as in a run with no one to answer, is not now. Say for a `package` proposal that it must be made in the package's own repo and released: edits to `.claude/` here are replaced on the next install. Filing it here keeps it in view until someone does.

**Do not edit `spec.md`, `specs/constitution.md`, `CLAUDE.md` or `.claude/`.** A human applies the proposals.

## 4. File

File what the user chose to file, in one batch. If the tracker has no `finding` or `proposal` label yet, create it first (on GitHub, `gh label list`, `gh label create finding`, `gh label create proposal`). One issue each:
- a finding labelled `finding`, titled `<NNN-slug>: <what's wrong>` (or `component <name>: …`), with what was seen, how to reproduce it and the commit it came from;
- a proposal labelled `proposal`, titled `<NNN-slug>: <the lesson>` for the constitution or a decision to promote, or `package: <the lesson>` for the package, with the diff and the changes it was seen in.

Git keeps their status, not the tracker: a commit whose message says `Closes #N` closes one (the commit that fixes a finding or applies a proposal), and a later retro's `Dismissed:` line rejects one. Use the tracker's own tool (the GitHub commands above are an example); this is the only time a skill changes the tracker, and only `/spec #N` reads it. With no tracker, file nothing.

## 5. Commit

Write the retro from [assets/retro-template.md](assets/retro-template.md), with the agent's text for each part, without the template's comments, and one line under **Decisions** for each finding and proposal: `Filed: #N <title>`, `Not filed: <item>`, `Dismissed: <item> — <reason>`, or, with no tracker, `Open: <item>` for what the user would file. Each item starts with its issue title, filed or not (`<NNN-slug>: …`, `component <name>: …` or `package: …`), so `open_items.py` can tell whose it is. Commit it on the change's branch as the message of the `Retro NNN: <the plan's title>` commit, with no files (`git commit --allow-empty -F <file>`), and push. It is one of the pull request's commits, so the user reviews it before merging. Never merge.
