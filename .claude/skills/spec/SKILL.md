---
name: spec
description: Capture new work, or create or revise the living spec for a capability (specs/NNN-slug/spec.md) or a shared component (specs/components/<name>.md), covering the user journey, testable acceptance criteria and decisions, keep the glossary in step, validate the result, and write the plan /build works from, after checking for duplicates; commit both on a spec branch. Use when the user runs /spec or wants to change what a capability or component should do.
disable-model-invocation: true
argument-hint: "[NNN | component name] [what changed] | <a new idea>"
---

# /spec — the living spec

What the user typed after `/spec`, called "the request" below; empty means they typed nothing. If it shows a literal placeholder, you opened this file yourself: the request is then what the user, or the skill that sent you here, asked for.

<request>
$ARGUMENTS
</request>

Read `.claude/rules/pdlc.md` first: the steps below rely on its rules, and it isn't loaded by itself.

`spec.md` holds the current behaviour of one capability, as the Principles in `.claude/rules/pdlc.md` describe; the work to get there is planned in `specs/plans/` on the change's branch, and open problems are lines in `specs/findings.md`.

The glossary, capability specs and component specs work together as `.claude/rules/specs.md` describes; follow its rules for every file you write here.

Read files with the Read tool and search them with the Grep tool, or with `grep` where the session has none, never with a shell one-liner (`python3 -c`, `cat`, `sed`): a one-liner may need the user's approval each time. Change the specs, the glossary and the plan with the Edit and Write tools, never with a script, even for many edits at once.

## Choose what to work on

- Read `specs/constitution.md` and `specs/glossary.md`. If either doesn't exist, stop and tell the user to run `/bootstrap` first. If **Project principles** is empty or the glossary has no entries, run a short grounding interview, as in `/bootstrap`: the actors and domain terms this work touches, and any principle it depends on. Ask once the steps below have found no open change to wait for and you have read the spec. Keep each entry and principle the user confirms, and write them only once **Work on a branch** (below) has you on the change's branch, never on the default branch; if the change must wait for an open one, write none. If the user would rather skip it, new terms are added as deferred answers, marked **Assumed for now**.
- If the request names an issue in the tracker, by its id as the tracker writes it (`#12` on GitHub, `PROJ-12` on Jira) or its link, read it with the tracker's tool (on GitHub, `gh issue view 12`). Its title's `NNN-slug:` (or `component <name>:`) prefix gives the capability, and its body, with the rest of the request, is the change to make. The change fixes it: list it under **Fixes findings** in the plan, as its id and title, and `/build`'s record closes it. If it has no such prefix, as when someone filed it by hand, route it as new work (below), treating its title and body as what the user asked for; the change fixes it all the same, so it too goes under **Fixes findings**.
- If the request starts with a number, use `specs/NNN-*/`. If it names a component, use `specs/components/<name>.md`. With an empty request, ask the user what to change, and route their answer as these steps say.
- Otherwise the request is new work. List the capabilities and components with `python3 .claude/skills/spec/scripts/check_specs.py --index`: one line each, with its Summary line and the components it uses, so you needn't open every spec. Its `file` lines are other files in `specs/`: read one when its summary says this change needs it. If only one could take the change, change that capability, and go on. If more than one could, such as two that take the same input or have the behaviour it changes, ask the user which, naming each, even when one seems the better fit: it is the user's choice, not a guess to make for them. Ask too when it isn't clear. If none does, it is a new capability: tell the user so, and pick the next number: the index's next folder number, which counts the unmerged branches too (run `git fetch --prune` first), and a short kebab-case slug for the capability, not the change (`slugs`, not `add-slug-length-cap`).
- Do **Work on a branch** (below) first: an open change to this capability may stop you before anything else. Then read `spec.md`, on that branch if one is open, and the component specs it references.
- Read `specs/findings.md` on that branch, if it exists: the lines that start with this capability, a component it uses or `no spec` are problems this change may fix.
- **Nothing to build?** If the change alters no criterion, guarantee or decision, and the code already does what the spec says, such as a clearer sentence, a fixed link or a new glossary entry, a plan would have no work in it. Say so and make it in one step instead, as `.claude/rules/change.md` says, on the branch you are on if you have made one, with a `Closes <issue>` line in the commit for the issue the request named, if any. Then stop. A bug the spec already rules out does need a plan: its test and its fix.

## Work on a branch

Spec changes are made on a branch, without asking, as **Branches and pull requests** in `.claude/rules/pdlc.md` says: it says how to find the unmerged `spec/NNN-*` branches for this capability and which plan belongs to each. Look for one before you read the spec, so an open change stops you before any work:
- Its plan is still on the branch (not built yet, its last `Spec NNN:` commit ends its first line with `(review open)`, or `/build` stopped before its last commit, as that branch's last commit or the user says): if this change belongs with it, such as a criterion or decision `/build` said must change, amend that plan there (see **Write the plan**). If not, stop: tell the user the open change must be built and merged first (`/build NNN`, then their merge), and start nothing.
- It has no plan (built, or with nothing to build, waiting for the merge): stop, and ask the user to merge it first, after `/sync <branch>` if it no longer merges as it is.
- For a component change, look only for a branch of the first capability it affects, whose number its own branch takes. Another capability's open change may touch the same component: `/sync` combines the two once one is merged.
- A branch that the request says this change replaces doesn't count as open. Take what still holds from its specs, and name it in the plan, for `/build` to reuse its tests and code.
- None: create `spec/NNN-<change>` (a few words in kebab case, e.g. `spec/001-length-cap`) from the up-to-date default branch.

## Use the glossary

When you need a term the glossary doesn't have, or a definition no longer fits, propose the entry (term, type, one-line definition, owning spec if any) and add it to `specs/glossary.md` once the user confirms. Changing or removing one may change every spec that uses the term: check each of them. Extra detail beyond the one line belongs in the owning spec, which the glossary links to.

## Domain interview

Before the build interview, interview the user about the problem and its domain, as `.claude/rules/grill.md` describes: all of it for a new capability, and only what the change opens for one that exists, which may be nothing. Focus on why, for whom, and what goes in and out, not the solution:
- **Problem:** who is affected, what hurts today, why now, and how we'd know it's solved.
- **Actors:** who acts (people, roles, external systems), named with glossary terms.
- **Inputs** and **outputs:** what each actor gives the capability and from where, and what they get back or see.
- **Edge cases:** unusual but valid situations (empty, very large, duplicate, concurrent, first use).
- **Error states:** what can go wrong from the actor's point of view, and what they should see or be able to do then.

The answers become the spec's Summary line and Goals, the journey and the acceptance criteria. In Goals, what gets better for whom is the **Outcome:**, how people manage without the capability, and what hurts then, is **Without it:**, and how we'd know it's solved is **Measured by:**.

## Create a capability spec (no spec.md yet)

1. Read the code the capability touches, so the plan fits the real codebase.
2. **Build interview.** Interview the user as `.claude/rules/grill.md` describes, until the build is settled: the components it uses or needs (existing component specs, code it shares with other capabilities), the architecture (where the code lives, data and API shapes, libraries, how it fits the existing patterns) and testability (how each criterion will be proved, what needs a seam or a fake, what is hard to test). Turn the domain interview's answers into the journey and acceptance criteria as you go, and ask where one is too vague to test. How it is built goes in the plan. An answer with more than one reasonable option becomes a **Decision**, one about the build only when the code won't show its reason.
3. Create the capability folder (`specs/NNN-slug/`). Write `spec.md` only once no interview question is open (no open branch of the decision tree, as `.claude/rules/grill.md` calls it): every question is answered or deferred, its assumed answer marked under **Decisions**. Write it from [assets/spec-template.md](assets/spec-template.md):
   - **User journey**, **acceptance criteria** and **Decisions** (each with its alternatives and a one-line reason) follow `.claude/rules/specs.md`. Keep the journey to about 10 steps. Record only choices a reader would otherwise question or that constrain the code, and ask the user about open choices rather than deciding them silently.
   - **Components used:** links to their specs, by glossary name, or "none".
4. Run **Validate** (below). Then **write the plan**, which asks the user once, after the review.

## Revise a capability spec (spec.md exists)

1. Apply the change the user describes (the request or the conversation). If the change raises open questions, or touches components, architecture or testability, run a build interview limited to what the change touches. Update journey, criteria and decisions together so they stay consistent. Fix an `impl/section` WARN as it says. Rewrite criteria in place so they describe the behaviour wanted now; delete criteria that no longer apply (their tests are changed by a task in the plan).
2. If the change alters a decision, edit its line under **Decisions** with the new choice and reason. Say what it replaced in the plan (below).
3. If the change needs a shared component to behave differently, revise the component spec first (below), then this spec.
4. Read the whole spec again against what changed: the Summary, Goals, Non-goals and journey must not still say what a changed criterion or decision no longer says. Fix what they contradict before the review, which would otherwise need a round for it.
5. Run **Validate**. Then **write the plan**, which asks the user once, after the review.

## Shared components

- **When to create one:** when a second capability needs the same behaviour as an existing one, as the shared-components rule in `.claude/rules/specs.md` defines it. Check this whenever a capability is created or changed.
- **Creating:** move the shared behaviour out of the first capability's criteria into `specs/components/<name>.md` from [assets/component-template.md](assets/component-template.md) (create `specs/components/` if needed). Give it a glossary entry of type component. Its guarantees are numbered G1, G2… and are testable, like acceptance criteria. List both capabilities under **Used by**, and replace the moved text in each capability spec with a reference to the component.
- **Changing:** revise the component spec first, then each capability that depends on it. List every capability under **Used by**, check that its acceptance criteria still hold with the new guarantees, and update those that don't (with the user's agreement). The plan for a component change lists every affected capability spec in its Context.

## Validate (after every create or revise)

First run the link checker from the repo root: `python3 .claude/skills/spec/scripts/check_specs.py`. It checks ids, that every journey step names a criterion and every criterion is reached, the tests that name them, components and their **Used by**, glossary entries and the links between specs, and prints one line per problem (`ERROR <rule> <file>:<line> <message>`). Fix every ERROR the change caused; report errors that were already there. `tests/…` WARN lines are expected for work not built yet, or tests the plan changes. A `summary/section` WARN on a spec the change touches means it was written before the Summary line: move its Summary (or a component's Purpose) section to the `Summary:` line under the heading. Fix each `glossary/lower-case` WARN in text the change wrote, before the review, which would otherwise need a round for it: write the glossary term as it is written, or, if the plain word is meant, a word that isn't a term. If Python 3 isn't available, check those by hand and tell the user you did.

Then check what needs judgement. Fix wording, ids and links yourself. When a check turns on a choice the interview didn't settle (a behaviour, the scope, a component, a decision), don't decide it while fixing: take it back to the interview as an open branch, as `.claude/rules/grill.md` describes, then update the spec and validate again. Report what is left to the user.
1. **Terms:** every domain term, actor and component used is in `specs/glossary.md`, with the same meaning; no term is defined inside a spec.
2. **Components:** no component behaviour is restated in the capability spec.
3. **Criteria:** each criterion follows "What a criterion covers" in `.claude/rules/specs.md`. Merge criteria that read like test cases into one that states the rule, and remove criteria for internal errors that can't happen.
4. **Language:** the spec follows "Writing" in `.claude/rules/specs.md`: plain language, no churn narrative, no jargon. Rewrite what fails.

## Write the plan

Each spec change gets **one plan**, `specs/plans/NNN-<change>.md` on its branch, with its tasks as a checklist inside it; `/build` works from it and deletes it in its last commit. Work is fixed forward (principle 2 in `.claude/rules/pdlc.md`): a criterion that changes after its work merged gets a new spec change and plan that update the code and tests.

1. **Look for duplicates first.** **Work on a branch** has settled the open changes before any work: you are amending the one open plan, or none is open for this capability. When amending, read the plan as it stands and add only what it doesn't cover yet, without unticking what is done. Then take the lines of `specs/findings.md` you read: one that describes a problem this change fixes goes under **Fixes findings**, word for word. Leave it in the file: `/build` deletes it with the fix. Tell the user what you found and what you'll do about each.
2. **Draft the plan** from [assets/plan-template.md](assets/plan-template.md), filling each section as its comment says.
3. **Independent review.** Ask the `spec-reviewer` agent to review the change. Give it the capability folder (or component spec), the plan's path, the issue the request named, if any (its id, title and body), and the user's request and answers, word for word (say so when nobody could answer), nothing else: it reads the change, the plan and the findings file from the branch, and you don't pass on your reasoning, so its review isn't anchored on yours. Fix every BLOCKER in the spec or the plan and run **Validate** again for spec fixes. A BLOCKER or SUGGESTION that turns on a choice the interview didn't settle (e.g. a criterion that contradicts a decision, where either could be right) goes back to the interview as an open branch; don't pick the answer while fixing. For a BLOCKER under `request`, change the spec so that it keeps what the user asked for; never settle it by taking the promise out of the spec or the plan. Only the user can give up part of a request, so when nobody can answer, keep the request. Then ask a new agent, started with the Agent tool and given the same things as the first: never a SendMessage to the one before, which would check only its own points. After two rounds, tell the user what is still open. If a BLOCKER is open and the user doesn't accept it, don't leave the work uncommitted: skip step 4, commit and push as step 5 says with `(review open)` at the end of the first line and each open BLOCKER in the **Spec review** line, as still open, and stop. `/build` doesn't start on it; `/spec NNN` goes on from there, and its commit has no such mark. A fix you make for a BLOCKER of the last round has had no reviewer: show the user each one with its fix at **Confirm once**, and mark it in the record as fixed after the last round, not re-reviewed. For each BLOCKER the user accepts, add a line to `specs/findings.md`, as `.claude/rules/specs.md` says, and name it in the **Spec review** line as accepted. For SUGGESTIONs, apply the ones you agree with and list the rest for the user. Name each one you apply after the last round in the **Spec review** line too, as the message below has it. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/spec-reviewer.md`, and tell the user it wasn't independent.
4. **Confirm once.** Show the user a summary of the spec change (for a revision, the diff summary), with what the review changed (each fix made after the last round shown with its BLOCKER, since no reviewer checked it), the plan, the duplicate check and the review result, and ask them to confirm the scope in conversation. If they change something, update the spec and the plan and validate again; ask the reviewer again only if a criterion, decision or the plan's scope changed.
5. Once the user confirms, **commit the spec change and the plan together** on the branch, and push it. The commit message is the record `/retro` reads:

   ```
   Spec NNN: <what changes, in a few words>

   Asked: <the user's request, and their answers that settled a choice, word for word, without secrets; each choice made for them is under Assumed>
   Spec review: <rounds> rounds, <verdict> (BLOCKERs: <for each, its rule: what it was, in a few words, and the round it was fixed in, "fixed after the last round, not re-reviewed", "accepted" or "still open">, or none; suggestions applied after the last round, not re-reviewed: <each, in a few words, or none>; suggestions left open: <each, in a few words, and why, or none>)
   Assumed: <each decision this change marked Assumed, by id and its choice in a few words, for the user to confirm; or none>
   Plan: specs/plans/NNN-<change>.md
   Replaces <branch> (only when this change replaces an open branch, as the request says)
   ```

   Open no pull request: `/build` opens it once the work is built. Tell the user the branch, and offer to start `/build NNN` on it now, in this session. If they say yes, run it as that skill says; if not, they run it later, or someone else does.

## Rules

- Edit only `specs/glossary.md` (after the user confirms an entry), `specs/findings.md` (to add a line for a problem you or the user notice and this change leaves), the capability folder, the component specs the change needs, the other capability specs listed under **Used by** of a component you create or change (to replace moved text with a reference, or keep their criteria in step), and a new folder when the user agrees to a split; and this branch's plan in `specs/plans/`.
- No tasks, changelog or open-problem list in any spec: tasks go in the plan, open problems go in `specs/findings.md`.
- No production code or tests here; that's `/build`.
- Never merge, and never file or edit issues. Commit only spec files and the plan (the ones listed above) on the spec branch.
