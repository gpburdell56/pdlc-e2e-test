---
name: idea
description: Capture a new idea for the AI PDLC, for an existing capability or a new one, by interviewing the user about its domain until no question is left open, and start its plan on a spec branch. Use when the user runs /idea or wants to start new work.
disable-model-invocation: true
argument-hint: <one-line description of the idea>
---

# /idea — capture the problem

Turn the user's idea ($ARGUMENTS) into a short problem statement and the domain around it. Focus on **why**, **for whom** and **what goes in and out**, not the solution.

Specs in this repo describe **capabilities** and live indefinitely. Each idea starts the plan of one change, `specs/plans/NNN-<change>.md` on its branch `spec/NNN-<change>`; `/spec` turns that same file into the plan once the idea is in the spec.

Both interviews below follow `.claude/rules/grill.md`: one question at a time with a recommended answer, a visible list of open branches, and no stopping until every branch is answered or deferred.

## Steps

1. **Ground.** Read `specs/constitution.md` and `specs/glossary.md`. If either doesn't exist, stop and tell the user to run `/bootstrap` first.
   If **Project principles** is empty, or the glossary has no entries, run a short **grounding interview** first, as in `/bootstrap`: the actors and domain terms this idea touches, and any project principle it depends on. Note each entry or principle the user confirms; write them in step 5, once the branch exists. If the user would rather skip it, go on; new terms then go under Open questions.
2. **Look for an existing capability first.** Read the Summary of each `specs/NNN-*/spec.md` (only the Summary section). If one already covers the area of this idea, propose adding the idea there and confirm with the user.
   - Existing capability: first judge the size of the change, as **Size of a change** in `.claude/rules/pdlc.md` defines it, and write the size line. A small or wording change needs no idea: suggest `/spec NNN <change>` and stop, unless the user wants the idea captured anyway. When unsure, it is full. Read the rest of that spec too, so the interview doesn't ask what it already settles.
   - New capability: a new capability is always full; write the size line `Size: full — new capability`. Pick the next number: the highest among the `specs/NNN-*` folders and the unmerged `spec/NNN-*` branches, plus one, zero-padded to three digits (the first is `001`). Make a short kebab-case slug for the **capability**, not the one change (e.g. `slugs`, not `add-slug-length-cap`); `/spec` creates `specs/NNN-slug/` from it.
3. **Domain interview.** Interview the user until the problem and its domain are settled. Cover:
   - **Problem:** who is affected, what hurts today, why now, and how we'd know it's solved.
   - **Actors:** who acts (people, roles, external systems), named with glossary terms.
   - **Inputs:** what each actor gives the capability, and where it comes from.
   - **Outputs:** what each actor gets back or sees.
   - **Edge cases:** unusual but valid situations (empty, very large, duplicate, concurrent, first use).
   - **Error states:** what can go wrong from the actor's point of view, and what they should see or be able to do then.
   Questions about components, architecture, libraries or how to test are build questions: note them under Open questions for `/spec` and don't pursue them here.
4. **Branch.** Before writing, put the idea on a spec branch, as **Branches and pull requests** in `.claude/rules/pdlc.md` says (it also says how to find an unmerged branch for the capability): continue on an unmerged `spec/NNN-*` branch whose plan has no tasks yet, branch from one whose plan has tasks, or create `spec/NNN-<change>` (a few words in kebab case) from the up-to-date default branch. Don't ask first.
5. **Write** the idea as the start of the change's plan, `specs/plans/NNN-<change>.md` (the branch name without `spec/`), from [assets/idea-template.md](assets/idea-template.md). Keep the Problem through Signals sections under a page; Domain is short lines, not acceptance criteria. Deferred branches go under Open questions, each with its options and an **Assumed for now** answer, so `/spec` starts from a concrete proposal the user can accept or change.
6. **Commit** the plan file (and any glossary or constitution entries from the grounding interview) on that branch, and push it.
7. Show the user the result, the questions you closed and deferred, the branch, and suggest the next step: `/spec NNN`, which continues on the same branch.

## Rules

- Write only the plan file in `specs/plans/`, and commit only on its spec branch; never merge. Write `specs/constitution.md` (Project principles only) or `specs/glossary.md` only during the grounding interview, and only after the user confirms each entry.
- No solution design, no tasks, no code here. Components, architecture and testability are for /spec.
