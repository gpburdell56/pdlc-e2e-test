---
name: spec
description: Create or revise the living spec for a capability (specs/NNN-slug/spec.md) or a shared component (specs/components/<name>.md), covering the user journey, testable acceptance criteria, decisions and implementation, keep the glossary in step, validate the result, and write the plan /build works from, after checking for duplicates; commit both on a spec branch and open a draft pull request. Use when the user runs /spec or wants to change what a capability or component should do.
disable-model-invocation: true
argument-hint: "[NNN | component name] [what changed]"
---

# /spec — the living spec

`spec.md` holds the current behaviour of one capability, as principles 1 and 2 in `.claude/rules/pdlc.md` describe; the work to get there is planned in `specs/plans/` on the change's branch, and open problems are `finding` issues in the tracker named in `specs/constitution.md`. It stays within the **Spec limits**: the defaults in `.claude/rules/pdlc.md`, or the constitution's overrides.

The glossary, capability specs and component specs work together as `.claude/rules/specs.md` describes; follow its rules for every file you write here.

## Choose what to work on

- If $ARGUMENTS starts with a number, use `specs/NNN-*/`. If it names a component, use `specs/components/<name>.md`.
- Otherwise use the most recently changed capability folder, and say which one you picked.
- Do **Work on a branch** (below) first, then read, as they are on that branch: `specs/constitution.md`, `specs/glossary.md`, the plan `/idea` started on this branch, if any (`specs/plans/<branch without spec/>.md`), `spec.md` if it exists, and the component specs it references.
- If the constitution names an **Issue tracker**, list the open `finding` issues whose title starts with this capability's folder name (or `component <name>:`): the change may fix one. Without a tracker, skip this.

## Size the change

Before anything else, state the size of the change and why on the size line, as **Size of a change** in `.claude/rules/pdlc.md` defines them: wording, small or full. Judge from the request and the current spec; when unsure, it is full. Write the size line as a message of its own as soon as you have read them, before any interview question, edit or measure: the size picks the path you take, so state it before taking it, not only in your final summary. Then follow the matching path:
- **Wording:** edit the spec, run **Validate** and measure the change with `check_specs.py --size` (below). A wording change writes no plan and needs no interview or review: commit the spec on its branch, push, and open a ready (not draft) pull request with `gh pr create`, writing the link on its own line, `Pull request: <link>`, following the stacked pull request rule in `.claude/rules/pdlc.md` if the branch stacks (without pull requests, tell the user the branch to merge). Then stop.
- **Small:** interview only the questions the change opens, then revise the spec, validate and write the plan as usual.
- **Full:** everything below, starting from the build interview.

Before committing, measure the change itself: `python3 .claude/skills/spec/scripts/check_specs.py --size`. If it reports a larger size than you stated, say so on a new size line, such as `Size: full (was small) — <what grew>`, and switch to the full path for what is left: interview the questions you skipped, update the spec, validate again, then write the plan.

## Work on a branch

Spec changes are made on a branch, as **Branches and pull requests** in `.claude/rules/pdlc.md` says (including how to find unmerged branches); don't ask before branching, committing or pushing. Before editing anything, look for an unmerged `spec/NNN-*` branch for this capability:
- One whose plan has no tasks yet came from `/idea`: check it out and continue on it.
- One whose plan has tasks isn't built yet. If that plan already covers this change, amend it there (see **Write the plan**). Otherwise stack on it: create the new branch from it, say so, and fill in the new plan's **Stacks on** line with it. The new branch carries the base's plan file until the base is built; never edit or delete another branch's plan.
- None: create `spec/NNN-<change>` (a few words in kebab case, e.g. `spec/001-length-cap`) from the up-to-date default branch.
- The plan for branch `spec/NNN-<change>` is `specs/plans/NNN-<change>.md`.
- For a component change, name the branch after the first capability it affects.

## Use the glossary

When you need a term the glossary doesn't have, or a definition no longer fits, propose the entry (term, type, one-line definition, owning spec if any) and add it to `specs/glossary.md` once the user confirms. Extra detail beyond the one line belongs in the owning spec, which the glossary links to.

## Create a capability spec (no spec.md yet)

1. Read the code the capability touches, so the implementation fits the real codebase.
2. **Build interview.** Interview the user as `.claude/rules/grill.md` describes, until the build is settled: the idea's open questions (start from each **Assumed for now** answer and ask the user to accept or change it), then the components it uses or needs (existing component specs, code it shares with other capabilities), the architecture (where the code lives, data and API shapes, libraries, how it fits the existing patterns) and testability (how each criterion will be proved, what needs a seam or a fake, what is hard to test). Turn the idea's **Domain** lines into the journey and acceptance criteria as you go, and ask where a domain line is too vague to test. Each answer with more than one reasonable option becomes a **Decision**.
3. Create the capability folder the plan names (`specs/NNN-slug/`). Write `spec.md` only once no branch is open: every question is answered or deferred with an **Assumed for now** answer. Write it from [assets/spec-template.md](assets/spec-template.md):
   - **User journey**, **acceptance criteria** and **Decisions** (each with its alternatives and a one-line reason) follow `.claude/rules/specs.md`. Keep the journey to about 10 steps. Record only choices a reader would otherwise question or that constrain the code, and confirm open choices with the user rather than deciding silently.
   - **Implementation:** the components it uses (links to their specs, by glossary name), the code that belongs to this capability alone, data and API shapes, risks, and the table of code and tests for each criterion.
4. Run **Validate** (below), present a summary and ask the user to confirm the scope in conversation. Then **write the plan**.

## Revise a capability spec (spec.md exists)

1. Apply the change the user describes ($ARGUMENTS, the conversation, or the idea in the plan `/idea` started on this branch). If the change raises open questions, or touches components, architecture or testability, run a build interview limited to what the change touches. Update journey, criteria, decisions and implementation together so they stay consistent. Rewrite criteria in place so they describe the behaviour wanted now; delete criteria that no longer apply (their tests are changed by a task in the plan).
2. If the change alters a decision, edit its line under **Decisions** with the new choice and reason. Say what it replaced in the plan (below).
3. If the change needs a shared component to behave differently, revise the component spec first (below), then this spec.
4. Run **Validate**, show the user the diff summary and confirm in conversation. Then **write the plan**.

## Shared components

- **When to create one:** when a second capability needs the same behaviour as an existing one, as the shared-components rule in `.claude/rules/specs.md` defines it. Check this whenever a capability is created or changed.
- **Creating:** move the shared part out of the first capability's Implementation into `specs/components/<name>.md` from [assets/component-template.md](assets/component-template.md) (create `specs/components/` if needed). Give it a glossary entry of type component. Its guarantees are numbered G1, G2… and are testable, like acceptance criteria. List both capabilities under **Used by**, and replace the moved text in each capability spec with a reference to the component.
- **Changing:** revise the component spec first, then each capability that depends on it. List every capability under **Used by**, check that its acceptance criteria still hold with the new guarantees, and update those that don't (with the user's agreement). The plan for a component change lists every affected capability spec in its Context.

## Validate (after every create or revise)

First run the link checker from the repo root: `python3 .claude/skills/spec/scripts/check_specs.py`. It reads every spec, component spec and the glossary, and prints one line per broken link (`ERROR <rule> <file>:<line> <message>`), so you don't need to open the other specs to find them. Fix every ERROR the change caused; report errors that were already there. WARN lines about code or test paths are expected for work not built yet. If Python 3 isn't available, do checks 1–4 by hand and tell the user you did.

Then check the spec. Fix wording, ids and links yourself. When a check turns on a choice the interview didn't settle (a behaviour, the scope, a component, a decision), don't decide it while fixing: take it back to the interview as an open branch, as `.claude/rules/grill.md` describes, then update the spec and validate again. Report what is left to the user. The script covers the mechanical parts of checks 1–4 (ids, journey and table coverage, components and Used by, glossary entries and links, links between specs); the rest needs your judgement:
1. **Terms:** every domain term, actor and component used is in `specs/glossary.md`, with the same meaning; no term is defined inside a spec. (The script checks journey actors and components; check the other terms yourself.)
2. **Journey:** every journey step names at least one AC id, and every acceptance criterion is reached from a journey step or marked as an edge case in the journey's alternatives.
3. **Components:** every component referenced has a spec in `specs/components/`, and that spec lists this capability under **Used by**. No component behaviour is restated in the capability spec (the script can't check this one).
4. **Implementation:** the table covers every acceptance criterion (and every guarantee, for a component spec).
5. **Criteria:** each criterion follows "What a criterion covers" in `.claude/rules/specs.md`. Merge criteria that read like test cases into one that states the rule, and remove criteria for internal errors that can't happen.
6. **Language:** the spec follows "Writing" in `.claude/rules/specs.md`: plain language, no churn narrative, no jargon. Rewrite what fails.
7. **Limits:** within the **Spec limits** (defaults in `.claude/rules/pdlc.md`, overrides in the constitution). If over a limit, don't trim requirements to fit. Propose splitting it: name the part that is a separate capability, the new `specs/NNN-slug/` folder, and which journey steps, criteria and decisions move. Split only after the user agrees, and leave a one-line link in each spec to the other.

## Write the plan

Each spec change gets **one plan**, `specs/plans/NNN-<change>.md` on its branch, with its tasks as a checklist inside it; `/build` works from it and deletes it in its last commit. Work is fixed forward (principle 2 in `.claude/rules/pdlc.md`): a criterion that changes after its work merged gets a new spec change and plan that update the code and tests.

1. **Look for duplicates first.** Read the plans on the unmerged `spec/NNN-*` branches for this capability (and, for a component, on the branches of the capabilities it's used by): `git show origin/<branch>:specs/plans/<name>.md`. Take the open `finding` issues you listed. For each candidate, decide:
   - An unmerged plan already covers this work: amend that plan and commit the spec change on its branch instead of a new one, delete the new branch if you made one, and update its draft pull request's description.
   - It overlaps in part: plan only the rest here, and name the other branch under **Out of scope**.
   - An open `finding` describes a problem this change fixes: list it under **Fixes findings**. `/build`'s record closes it.
   Tell the user what you found and what you'll do about each.
2. **Draft the plan** from [assets/plan-template.md](assets/plan-template.md). If `/idea` started the file, replace its Idea section with the plan: the idea is in the spec now, and git keeps it. The plan says what to do; the spec on its branch says what the behaviour is. A subagent with only the plan and the repo checked out on its branch must be able to do the work without asking anything. So:
   - Fill in the plan's **Size** line with the size and reason from your size line (the latest one, if the change grew).
   - List every criterion (or guarantee) the change adds, changes or removes, by its id and short name, and say which. For a changed criterion, say in one line what has to change in code and tests; for a removed one, which tests go. Don't copy their text: the spec on its branch has the wording, and the commit that adds the plan shows what changed.
   - List the decisions that constrain the work, and the guarantees of any component it relies on, the same way: by id and a few words.
   - Fill **Where to work** from the implementation section and a read of the code: exact files, functions, existing tests to extend, patterns to follow.
   - Include the test, lint and typecheck commands from the constitution.
   - Make tasks small and ordered, each naming its AC or G ids, as a checklist. Include tasks to change or remove tests for criteria that changed or were deleted.
   - State what's out of scope, including nearby criteria that belong to other changes.
   - The reader needs only the plan, the specs and glossary on the branch, and the code: no other links to follow.
   - Write it in plain language, as for specs: short active sentences, glossary terms, no jargon. The plan describes a change, so "currently" and "will" are fine here.
3. **Independent review.** Ask the `spec-reviewer` agent to review the change. Give it the capability folder (or component spec), the plan's path and the open findings you listed (number and title), nothing else: it reads the change and the plan from the branch, and you don't pass on your reasoning, so its review isn't anchored on yours. Fix every BLOCKER in the spec or the plan and run **Validate** again for spec fixes. A BLOCKER that turns on a choice the interview didn't settle (e.g. a criterion that contradicts a decision, where either could be right) goes back to the interview as an open branch; don't pick the answer while fixing. Then ask the agent again. After two rounds, stop and tell the user what is still open; don't commit while a BLOCKER is open unless the user accepts it, and name it in the **Spec review** line. For SUGGESTIONs, apply the ones you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/spec-reviewer.md`, and tell the user it wasn't independent.
4. Show the user the plan, the duplicate check and the review result.
5. **Commit the spec change and the plan together** on the branch, and push it. The commit message is the record `/retro` reads:

   ```
   Spec NNN: <what changes, in a few words>

   Size: <wording|small|full> — <why, from your latest size line>
   Spec review: <rounds> rounds, <verdict> (BLOCKERs: <rules, or none>)
   Plan: specs/plans/NNN-<change>.md
   ```

   With pull requests, open a draft pull request for the branch: `gh pr create --draft`, titled like the plan, with a body that gives the size, the spec review, the path of the plan and the findings it fixes. For a stacked branch, target the **Stacks on** branch and start the body with "Merge after #<its pull request>", as `.claude/rules/pdlc.md` says. Write the link on its own line, `Pull request: <link>`. Without pull requests, tell the user the branch: `/build` continues on it.

## Rules

- Edit only `specs/glossary.md` (after the user confirms an entry), the capability folder, the component specs the change needs, the other capability specs listed under **Used by** of a component you create or change (to replace moved text with a reference, or keep their criteria in step), and a new folder when the user agrees to a split; and this branch's plan in `specs/plans/`.
- No tasks, changelog or open-problem list in any spec: tasks go in the plan, open problems are `finding` issues.
- No production code or tests here; that's `/build`.
- Never merge, and never file or edit issues. Commit only spec files and the plan (the ones listed above) on the spec branch.
