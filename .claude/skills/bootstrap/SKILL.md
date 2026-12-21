---
name: bootstrap
description: Set up the current repository for the AI PDLC (Idea → Spec → Build → Retro). Use once per repo, when the user runs /bootstrap or asks to set up spec-driven development.
disable-model-invocation: true
---

# Bootstrap the AI PDLC

Prepare this repository so the `/spec`, `/build` and `/retro` skills can run. The setup is safe to run again: never overwrite a file that already exists; report it and move on.

## Steps

1. **Inspect the repo.** Find the language(s), the test framework and the command that runs the tests (package.json scripts, pyproject, Makefile, go.mod, etc.). If there is no test framework, say so and propose one; do not install it without the user's OK.

2. **Ask the user which issue tracker to use, only for findings and proposals.** Plans, tasks and the record of each change live in git (`specs/plans/` on each spec branch, and the commit messages); the tracker holds only what `/retro` files once the user chooses: open problems found along the way, labelled `finding`, and lessons to apply, labelled `proposal`. Offer what the repo suggests first (e.g. GitHub Issues if the remote is on GitHub and `gh` is available), plus Jira, Linear, or another tool they name. "None" is fine: `/retro` then records what the user would file as `Open:` lines in its commit. Record in the constitution's **Issue tracker** line:
   - the tracker and where (repo, project key, team), or "none";
   - how Claude reaches it (e.g. `gh` CLI, a Jira or Linear MCP server). Check that access works with a read-only call (e.g. `gh auth status`, `gh repo view`) and tell the user if it doesn't;
   - the convention: two labels, `finding` and `proposal`, and a title that starts with the capability's folder name (`001-slugs: …`) or `component <name>: …`.
   Also record the **Pull requests** line: the host and how Claude reaches it, such as GitHub pull requests through `gh` (the default when the remote is on GitHub and `gh` works) or GitLab merge requests through `glab`; otherwise ask. What "none" means is in **Branches and pull requests** in `.claude/rules/pdlc.md`.
   Record the **Merge method** line: how pull requests are merged, and whether that keeps the commit messages, where `/retro` reads the records. On GitHub, read it (`gh api repos/<owner>/<name> --jq '{allow_merge_commit, allow_squash_merge, squash_merge_commit_message}'`); elsewhere, ask. If squash merges keep only the pull request title (`squash_merge_commit_message` is `BLANK` on GitHub), warn the user that the records of each change are then lost from the default branch, and suggest keeping the commit messages or using merge commits.
   If they don't want to choose now, write "none configured"; `/retro` asks again before it files anything.

3. **Create `specs/`** at the repo root, on a new branch `pdlc/bootstrap` from the up-to-date default branch (or on the existing one, if a previous run left it unmerged), with:
   - `specs/constitution.md`, from [assets/constitution.md](assets/constitution.md). Fill in the **Project** section from what you found in step 1 (stack, test command, lint command, issue tracker). **Project principles** and **Definition of done: additions** come from the grounding interview (step 4). The shared rules are in `.claude/rules/pdlc.md`, installed with the package; don't copy them into the constitution.
   - `specs/README.md`, from [assets/specs-readme.md](assets/specs-readme.md).
   - `specs/glossary.md`, from [assets/glossary.md](assets/glossary.md). Its first entries come from the grounding interview (step 4).

4. **Grounding interview.** Interview the user as `.claude/rules/grill.md` describes, about the principles every capability in this project must follow. Start from what the repo shows (README, code, existing conventions) and propose answers. Cover:
   - **Actors and domain terms:** who uses or acts on the system (people, roles, external systems), and the main concepts they deal with. Each becomes a glossary entry.
   - **Project principles:** rules that hold in this project only (e.g. compatibility promises, supported platforms, data the project must never store, performance or accessibility bars).
   - **Definition of done: additions:** checks this project adds to the base list in `.claude/rules/pdlc.md` (e.g. coverage, changelog, docs).
   Skip the interview for a section that already has entries; this skill may be run again. Write each glossary entry and constitution line once the user confirms it. A section the user doesn't want to fill stays empty; `/spec` offers the interview again later.

5. **Import the constitution into Claude's memory.** Add this line to the repo's `CLAUDE.md`, creating the file if it does not exist:

   ```
   @specs/constitution.md
   ```

   If `CLAUDE.md` already contains that line, leave it. Do not change anything else in `CLAUDE.md`. Do not edit `AGENTS.md`.

6. **Allow the skills' commands.** So the user isn't asked to approve every git and tracker command the skills run, offer permission rules for the project's `.claude/settings.json`, which is committed and shared with the team. Run `python3 .claude/skills/bootstrap/scripts/permissions.py`, with `--github` if the tracker is GitHub Issues or pull requests go through `gh`, and `--command "<cmd>"` for each of the test, lint and typecheck commands from step 1, and for the commands of another host's or tracker's CLI that the skills will run (such as `glab mr create`, `glab mr update`; never one that merges or deletes). It prints the rules it would add and writes nothing. Show them to the user, and say that its deny rules stop Claude from merging pull requests and deleting issues. Once they agree, run it again with `--write`: it only adds rules and keeps any already there. If they decline, write nothing; they'll be asked for each command instead.

7. **Commit and open a pull request.** Commit the files on `pdlc/bootstrap`, push, and open a pull request (on GitHub, `gh pr create`; without pull requests, tell the user the branch to merge). Don't ask first, as **Branches and pull requests** in `.claude/rules/pdlc.md` says; never merge.

8. **Report** in a short list: files created, files skipped because they existed, the detected test command, the issue tracker, the permission rules added (or declined), the pull request, and next step: merge the pull request, then `/spec <one-line description of the first piece of work>`.

## Rules

- Write only `specs/constitution.md` (create it, or fill it from the grounding interview), `specs/README.md`, `specs/glossary.md`, the one line in `CLAUDE.md`, `.claude/settings.json` only through the permissions script, once the user agrees (step 6). `specs/components/` is created by `/spec` when the first shared component appears.
- Do not create capability folders; `/spec` does that.
- Commit only on `pdlc/bootstrap`. Point the user to the assumed principles and glossary entries to review in the pull request.
