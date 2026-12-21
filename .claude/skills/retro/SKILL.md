---
name: retro
description: Run the retrospective of one change once it is built, before it merges, file the project findings the user chooses in the project's tracker and send the package findings and proposals they choose to the package's repo, and commit the retro as the message of a commit on its branch. /build runs it as its last step; use it when the user runs /retro.
disable-model-invocation: true
argument-hint: "[NNN or branch]"
---

# /retro — learn from each change

A retro looks back on one change, on its branch, once `/build` has written its record: `/build` runs these steps as its last one, in the same session. Run on its own, `/retro NNN` works on the capability's open `spec/NNN-*` branch whose plan `/build` has removed, or on the branch given in $ARGUMENTS. If there's none, say so: a change is ready for its retro once `/build` has written its record.

What it finds goes to one of two places. A problem with this project, or a lesson for its constitution, goes to the project's tracker. A problem with the package, or a change to it, goes back to the package's repo, where its maintainers and collaborators can fix it for every project that uses it:

**Package repo:** `gpburdell56/pdlc-e2e-test`

## 1. Ask

Ask the user two questions: what went well, and what was painful. They may skip them; then the answers are "not answered". Keep their words. These are the only questions before the list in step 3.

## 2. Review

List what is open in this project: `python3 .claude/skills/spec/scripts/open_items.py <NNN-slug> --package`, and for each component the change used, `python3 .claude/skills/spec/scripts/open_items.py component <name>`. It reads the earlier retros' Decisions lines and the `Closes` lines from git, and doesn't read the project's tracker.

Then see whether the package's repo can be reached. If the constitution's **Issue tracker** or **Pull requests** line names `gh`, run `gh repo view <package repo>` (it is private to its collaborators, so it fails without access or signed out); otherwise, as in a project that doesn't use `gh`, it can't be reached, and you run no `gh` command. If it can, list its open issues: `gh issue list -R <package repo> --state open --limit 200 --json number,title`.

Ask the `retro-reviewer` agent for the retro. Give it the branch, the plan's path and the commit that removed it, the user's answers word for word, what `open_items.py` printed, and the package's open issues (number and title) or "the package's repo can't be reached", nothing else: it reads the records, the specs, the earlier retros and the session counts itself, and you don't pass on your reasoning, so its retro isn't anchored on yours. If the agent can't be started, do the retro yourself from `.claude/agents/retro-reviewer.md`, and say in the retro that it wasn't independent.

## 3. Decide, once

Show the user one list: each FINDING and PROPOSAL the agent reported, and each SEEN line. For a `package` item, show the issue as it would be sent, written from [assets/package-issue.md](assets/package-issue.md): its reader can't see this project, so it must say everything needed to understand and fix the problem. Fill **What happened** from what this session saw, word for word, such as the command and the error it printed (the session counts hold no output). It carries no project details: put placeholders for the project's names, paths and text, and leave out its specs, code and commit messages, unless the user adds them.

Ask once, for each: **file** (or **send**, for a package item; **comment**, for a SEEN line), **not now**, or **no**. An item not answered, as in a run with no one to answer, is not now. Say for a `package` proposal that it is made in the package's repo and released: edits to `.claude/` here are replaced on the next install.

**Do not edit `spec.md`, `specs/constitution.md`, `CLAUDE.md` or `.claude/`.** A human applies the proposals.

## 4. File and send

Do what the user chose, in one batch.

- **This project's findings and proposals** go to the project's tracker, with its own tool. If it has no `finding` or `proposal` label yet, create it first (on GitHub, `gh label list`, `gh label create finding`, `gh label create proposal`). One issue each: a finding labelled `finding`, titled `<NNN-slug>: <what's wrong>` (or `component <name>: …`), with what was seen, how to reproduce it and the commit it came from; a constitution proposal labelled `proposal`, titled `<NNN-slug>: <the lesson>`, with the diff. With no tracker, file nothing.
- **Package findings and proposals** are sent to the package's repo: `gh issue create -R <package repo> --title "<what's wrong, or the lesson>" --body-file <file>`, with the body as the user saw it, and `--label finding` or `--label proposal` when `gh label list -R <package repo>` has it.
- **A SEEN line** becomes a comment on that issue: `gh issue comment <N> -R <package repo> --body "Seen again in bootstrap <version>: <what this change adds>"`.
- **When the package's repo can't be reached**, a package item goes to the project's tracker instead, labelled `package` (create the label first if it has none), titled `package: …`, with the same body, so someone with access can pass it on. With no tracker either, it is an `Open:` line.

Git keeps the project's items' status, not the tracker: a commit whose message says `Closes #N` closes one. Only `/retro` changes a tracker, and only `/spec #N` reads the project's.

## 5. Commit

Write the retro from [assets/retro-template.md](assets/retro-template.md), with the agent's text for each part, without the template's comments, and one line under **Decisions** for each item the user chose to file, send or comment on, or left for later: `Filed: #N <title>` (the project's tracker), `Sent: <package repo>#N <title>`, `Seen again: <package repo>#N`, or `Open: <title>` for one not filed (not now, or no tracker). An item the user said no to gets no line. Each title starts with whose it is (`<NNN-slug>: …`, `component <name>: …` or `package: …`), so `open_items.py` can tell. Commit it on the change's branch as the message of the `Retro NNN: <the plan's title>` commit, with no files (`git commit --allow-empty -F <file>`), and push. It is one of the pull request's commits, so the user reviews it before merging. Never merge.
