---
name: retro
description: Run a retrospective when a round of work on a capability is done, write specs/NNN-slug/retros/YYYY-MM-DD.md and propose improvements to the constitution and templates. Use when the user runs /retro.
disable-model-invocation: true
argument-hint: "[NNN]"
---

# /retro — learn from the work

## Gather

- Capability: `specs/NNN-*/` if given, otherwise the most recently changed folder (say which).
- Find the date of the most recent file in `retros/`, if any, and read only that one (to see whether earlier proposals were acted on). Don't read older retros.
- From the **Issue tracker** in `specs/constitution.md`: the issues labelled `spec:NNN-slug` closed since the last retro, which close when their pull requests are merged, (with their task checklists and comments, including the review result in each closing comment: BLOCKERs that keep recurring point to a rule or skill to improve), and the open ones labelled `finding`.
- From git on the default branch (only merged work), since the last retro: `git log -p -- specs/NNN-*/spec.md` (how the spec changed) and `git log --oneline -- <the capability's code paths>`.
- Read `spec.md` (especially Decisions) and `specs/constitution.md`.
- Run the link checker (`python3 .claude/skills/spec/scripts/check_specs.py`) as a health check of all specs, and include its errors in the retro under **Open findings**.
- Ask the user two questions: what went well, and what was painful. Keep their words.

## Write `retros/YYYY-MM-DD.md`

Create `retros/YYYY-MM-DD.md` in the capability folder from [assets/retro-template.md](assets/retro-template.md) (add `-2`, `-3` if one exists for today). Be specific: link the issues, cite spec revisions, work that had to be fixed forward in a later issue, tests that were hard to write. List the open `finding` issues with their status.

## Propose improvements

For each lesson that should change how future work is done, write a **proposed** edit as a fenced diff in the "Proposed changes" section. Choose where it belongs:
- A lesson about this project only: an edit to `specs/constitution.md`.
- A lesson that would hold in any project: a change to the PDLC package (`.claude/rules/pdlc.md`, the other rules, a skill or a template). Say that it must be made in the package's own repo and released: edits to `.claude/` in this project are replaced on the next install. Don't propose a constitution rule that contradicts the package rules; propose the package change instead. Also propose to promote any decision in **Decisions** that applies beyond this capability into a constitution **Project principle**, and to delete it from the spec once promoted.

**Do not edit `spec.md`, `specs/constitution.md`, `CLAUDE.md` or `.claude/`, and don't change issues.** A human reviews and applies the proposals.

## Commit

Commit the retro file on a new branch `retro/NNN-YYYY-MM-DD` from the up-to-date default branch, push it, and open a pull request with `gh pr create` so the user can review the proposals (without pull requests, tell the user the branch to merge). Don't ask first, as **Branches and pull requests** in `.claude/rules/pdlc.md` says; never merge. Commit only the retro file.
