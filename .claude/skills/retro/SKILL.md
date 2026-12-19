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
- From git on the default branch (only merged work), since the last retro:
  - The records: `git log --since=<last retro date> --format='%h %s%n%b' -- specs/NNN-*/ specs/plans/`. `/spec`'s commits (`Spec NNN: …`) give each change's **Size** and **Spec review**; `/build`'s last commits (`Build NNN: …`) give the review result (**Review**), the **Process** line, **Workarounds** and **Findings**. BLOCKERs that keep recurring point to a rule or skill to improve.
  - How the spec changed: `git log -p -- specs/NNN-*/spec.md`.
  - How each plan changed while it was built: `git log -p --follow -- specs/plans/<name>.md` for the plans named in the records (tasks added or dropped show where planning was wrong).
  - The code: `git log --oneline -- <the capability's code paths>`.
- From the **Issue tracker**, if the constitution names one: the open `finding` issues whose title starts with this capability's folder name (or `component <name>:`).
- The local trace, if this project keeps one (`.ai-pdlc/trace.jsonl`): `python3 .claude/skills/retro/scripts/trace.py summary --since <last retro date>` for sizes stated against measured, review rounds and BLOCKERs by rule, tests seen failing first, refused calls and scripts written on the fly, tokens per skill run and per review round, and the steps a path requires that the trace doesn't show. The trace holds only the sessions run on this machine; it names each run's branch, so match it to the records by branch and say how many of the changes it covers (e.g. "the trace covers 3 of 5 changes"). Compare a record's Process line with the trace where both exist. Tokens are a cost, not a score: compare them with the last retro's, and look for a loop behind a run that cost far more than others of its size (its review rounds, its red–green steps). Say which sources you used, and treat a step the trace doesn't show as not checked, never as done.
- Read `spec.md` (especially Decisions) and `specs/constitution.md`.
- Run the link checker (`python3 .claude/skills/spec/scripts/check_specs.py`) as a health check of all specs, and include its errors in the retro under **Open findings**.
- Ask the user two questions: what went well, and what was painful. Keep their words.

## Write `retros/YYYY-MM-DD.md`

Create `retros/YYYY-MM-DD.md` in the capability folder from [assets/retro-template.md](assets/retro-template.md) (add `-2`, `-3` if one exists for today). Be specific: cite the records and spec revisions (by commit), work that had to be fixed forward in a later change, tests that were hard to write. List the open `finding` issues with their status, and the new findings from the records.

## Propose improvements

A BLOCKER rule that recurs across changes, a size that is often measured larger than stated, or tests often not seen failing first point to a skill or rule to improve: propose the change. A workaround that appears in more than one change points to a gap in the package: propose the fix as a package change, such as a script the skill runs, a permission rule `/bootstrap` adds, or a skill instruction.

For each lesson that should change how future work is done, write a **proposed** edit as a fenced diff in the "Proposed changes" section. Choose where it belongs:
- A lesson about this project only: an edit to `specs/constitution.md`.
- A lesson that would hold in any project: a change to the PDLC package (`.claude/rules/pdlc.md`, the other rules, a skill or a template). Say that it must be made in the package's own repo and released: edits to `.claude/` in this project are replaced on the next install. Don't propose a constitution rule that contradicts the package rules; propose the package change instead. Also propose to promote any decision in **Decisions** that applies beyond this capability into a constitution **Project principle**, and to delete it from the spec once promoted.

**Do not edit `spec.md`, `specs/constitution.md`, `CLAUDE.md` or `.claude/`.** A human reviews and applies the proposals.

## File the findings

The records' **Findings** lines are open problems no one has filed yet. Drop any that a later change already fixed, and any that duplicate an open `finding` issue (say which). Show the rest to the user in one list and file them in one batch once they agree. If the tracker has no `finding` label yet (`gh label list` on GitHub), create it first (`gh label create finding`). File one issue each, labelled `finding`, titled `<NNN-slug>: <what's wrong>` (or `component <name>: <what's wrong>` for a component), with what was seen, how to reproduce it and the record it came from. Write each link on its own line, `Filed: <link>`. With no tracker, write them in the retro under **Open findings** instead. This is the only time `/retro` changes the tracker.

## Commit

Commit the retro file on a new branch `retro/NNN-YYYY-MM-DD` from the up-to-date default branch, push it, and open a pull request with `gh pr create` so the user can review the proposals (without pull requests, tell the user the branch to merge). Don't ask first, as **Branches and pull requests** in `.claude/rules/pdlc.md` says; never merge. Commit only the retro file.
