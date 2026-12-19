---
name: spec
description: Create or revise the living spec for a capability (specs/NNN-slug/spec.md) or a shared component (specs/components/<name>.md), covering the user journey, testable acceptance criteria, decisions and implementation, keep the glossary in step, validate the result, and file the work as one self-contained issue with a task checklist after checking for duplicates. Use when the user runs /spec or wants to change what a capability or component should do.
disable-model-invocation: true
argument-hint: "[NNN | component name] [what changed]"
---

# /spec — the living spec

`spec.md` describes the **current behaviour** of one capability, and lives as long as the capability does. It holds the current state only. The work to get there (one issue per change, tasks as its checklist), open problems and the record of each change live in the **issue tracker** named in `specs/constitution.md`; history is in git. The spec must stay within the **Spec limits** in the constitution.

The glossary, capability specs and component specs work together as `.claude/rules/specs.md` describes; follow its rules for every file you write here.

## Choose what to work on

- If $ARGUMENTS starts with a number, use `specs/NNN-*/`. If it names a component, use `specs/components/<name>.md`.
- Otherwise use the most recently changed capability folder, and say which one you picked.
- Read `specs/constitution.md`, `specs/glossary.md`, the folder's `idea.md` (pending ideas), `spec.md` if it exists, and the component specs it references.
- Read the **Issue tracker** line. If there is no issue tracker configured, prompt the user to choose one (as `/bootstrap` does) and record it in the constitution once they answer. You can still write the spec without one, but you can't file tasks.

## Size the change

Before anything else, state the size of the change and why, as **Size of a change** in `.claude/rules/pdlc.md` defines it: wording, small or full. Judge from the request and the current spec; when unsure, it is full. Then follow the matching path:
- **Wording:** edit the spec and run **Validate**. A wording change files no issue and needs no interview or review: commit the spec on its branch, push, and open a pull request with `gh pr create` (or, without pull requests, tell the user the branch to merge). Then stop.
- **Small:** interview only the questions the change opens, then revise the spec, validate and file the work as usual.
- **Full:** everything below, starting from the build interview.

Before committing, measure the change itself: `python3 .claude/skills/spec/scripts/check_specs.py --size`. If it reports a larger size than you stated, say so and switch to the full path for what is left: interview the questions you skipped, update the spec, validate again, then file.

## Work on a branch

Spec changes are made on a branch, as **Branches and pull requests** in `.claude/rules/pdlc.md` says; don't ask before branching, committing or pushing. Before editing anything:
- Look for an unmerged spec branch for this capability (`git branch -a --list '*spec/NNN-*'`) and open issues labelled `spec:NNN-slug`. If there is one, stack on it: create the new branch from that one and say so.
- Otherwise create `spec/NNN-<change>` (a few words in kebab case, e.g. `spec/001-length-cap`) from the up-to-date default branch.
- For a component change, name the branch after the first capability it affects.

## Use the glossary

When you need a term the glossary doesn't have, or a definition no longer fits, propose the entry (term, type, one-line definition, owning spec if any) and add it to `specs/glossary.md` once the user confirms. Extra detail beyond the one line belongs in the owning spec, which the glossary links to.

## Create a capability spec (no spec.md yet)

1. Read the code the capability touches, so the implementation fits the real codebase.
2. **Build interview.** Interview the user as `.claude/rules/grill.md` describes, until the build is settled: the idea's open questions (start from each **Assumed for now** answer and ask the user to accept or change it), then the components it uses or needs (existing component specs, code it shares with other capabilities), the architecture (where the code lives, data and API shapes, libraries, how it fits the existing patterns) and testability (how each criterion will be proved, what needs a seam or a fake, what is hard to test). Turn the idea's **Domain** lines into the journey and acceptance criteria as you go, and ask where a domain line is too vague to test. Each answer with more than one reasonable option becomes a **Decision**.
3. Write `spec.md` only once no branch is open: every question is answered or deferred with an **Assumed for now** answer. Write it from [assets/spec-template.md](assets/spec-template.md):
   - **User journey:** the main successful path as numbered steps, each naming the actor (a glossary term), what they do and see, and the AC ids it covers. Then one line per important alternative or failure path, also with AC ids. Keep it to about 10 steps. What the system does internally belongs in Implementation, not here.
   - **Acceptance criteria** in Given / When / Then form, each one provable by a test, with ids (AC1, AC2…) that are never reused.
   - **Decisions:** every choice with more than one reasonable answer (behaviour on bad input, defaults, formats, libraries), with an id (D1, D2…), the alternatives and a one-line reason. Only record choices a reader would otherwise question or that constrain the code. Confirm open choices with the user rather than deciding silently.
   - **Implementation:** the components it uses (links to their specs, by glossary name), the code that belongs to this capability alone, data and API shapes, risks, and the table of code and tests for each criterion.
4. Once an idea is in the spec, remove it from `idea.md` (delete the file if no ideas are left).
5. Run **Validate** (below), present a summary and ask the user to confirm the scope in conversation. Then **file the work**.

## Revise a capability spec (spec.md exists)

1. Apply the change the user describes ($ARGUMENTS, the conversation, or a pending idea in `idea.md`). If the change raises open questions, or touches components, architecture or testability, run a build interview limited to what the change touches. Update journey, criteria, decisions and implementation together so they stay consistent. Rewrite criteria in place so they describe the behaviour wanted now; delete criteria that no longer apply (their tests are changed by a task in the new issue).
2. If the change alters a decision, edit its line under **Decisions** with the new choice and reason. Say what it replaced in the issue (below).
3. If the change needs a shared component to behave differently, revise the component spec first (below), then this spec.
4. If the change came from `idea.md`, remove it from `idea.md`.
5. Run **Validate**, show the user the diff summary and confirm in conversation. Then **file the work**.

## Shared components

- **When to create one:** when a second capability needs the same behaviour as an existing one, as the shared-components rule in `.claude/rules/specs.md` defines it. Check this whenever a capability is created or changed.
- **Creating:** move the shared part out of the first capability's Implementation into `specs/components/<name>.md` from [assets/component-template.md](assets/component-template.md) (create `specs/components/` if needed). Give it a glossary entry of type component. Its guarantees are numbered G1, G2… and are testable, like acceptance criteria. List both capabilities under **Used by**, and replace the moved text in each capability spec with a reference to the component.
- **Changing:** revise the component spec first, then each capability that depends on it. List every capability under **Used by**, check that its acceptance criteria still hold with the new guarantees, and update those that don't (with the user's agreement). The issue for a component change is labelled `component:<name>` plus `spec:NNN-slug` for each affected capability.
- A capability spec never restates or overrides a component's behaviour; it names the component and relies on its guarantees.

## Validate (after every create or revise)

First run the link checker from the repo root: `python3 .claude/skills/spec/scripts/check_specs.py`. It reads every spec, component spec and the glossary, and prints one line per broken link (`ERROR <rule> <file>:<line> <message>`), so you don't need to open the other specs to find them. Fix every ERROR the change caused; report errors that were already there. WARN lines about code or test paths are expected for work not built yet. If Python 3 isn't available, do checks 1–4 by hand and tell the user you did.

Then check the spec. Fix wording, ids and links yourself. When a check turns on a choice the interview didn't settle (a behaviour, the scope, a component, a decision), don't decide it while fixing: take it back to the interview as an open branch, as `.claude/rules/grill.md` describes, then update the spec and validate again. Report what is left to the user. The script covers the mechanical parts of checks 1–4 (ids, journey and table coverage, components and Used by, glossary entries and links, links between specs); the rest needs your judgement:
1. **Terms:** every domain term, actor and component used is in `specs/glossary.md`, with the same meaning; no term is defined inside a spec. (The script checks journey actors and components; check the other terms yourself.)
2. **Journey:** every journey step names at least one AC id, and every acceptance criterion is reached from a journey step or marked as an edge case in the journey's alternatives.
3. **Components:** every component referenced has a spec in `specs/components/`, and that spec lists this capability under **Used by**. No component behaviour is restated in the capability spec (the script can't check this one).
4. **Implementation:** the table covers every acceptance criterion (and every guarantee, for a component spec).
5. **Criteria:** each criterion follows "What a criterion covers" in `.claude/rules/specs.md`. Merge criteria that read like test cases into one that states the rule, and remove criteria for internal errors that can't happen.
6. **Language:** the spec follows "Writing" in `.claude/rules/specs.md`: plain language, no churn narrative, no jargon. Rewrite what fails.
7. **Limits:** within the **Spec limits** in the constitution. If over a limit, don't trim requirements to fit. Propose splitting it: name the part that is a separate capability, the new `specs/NNN-slug/` folder, and which journey steps, criteria and decisions move. Split only after the user agrees, and leave a one-line link in each spec to the other.

## File the work in the issue tracker

Each spec change becomes **one issue**, with its tasks as a checklist inside it. Work is fixed forward: when a criterion changes after its work is done, the change gets a new issue that updates the code and tests. Closed issues are never reopened, so they stay an accurate record of what was done.

1. **Look for duplicates first.** Search the tracker for open and recently closed issues labelled `spec:NNN-slug` (or `component:<name>`), and for open issues with similar titles or keywords across the project. For each candidate, decide:
   - It already covers this work: don't file a new issue. If it's open and its copied criteria, decisions or tasks are out of date, update the open issue (edit its body, comment on what changed).
   - It overlaps in part: file the new issue for the rest only, and link the two.
   - A `finding` issue describes the problem this change fixes: link it, and close it from the new issue's work, not now.
   Tell the user what you found and what you'll do about each.
2. **Draft the issue** from [assets/issue-template.md](assets/issue-template.md). It must be self-contained: a subagent with only the issue and the repo must be able to do the work without asking anything. So:
   - Copy the acceptance criteria (or guarantees) and decisions verbatim from the spec, with their ids. For a changed criterion, include the old wording and what has to change.
   - Copy the glossary definitions of the terms the issue uses into **Terms**, and the guarantees of any component the work relies on.
   - Fill **Where to work** from the implementation section and a read of the code: exact files, functions, existing tests to extend, patterns to follow.
   - Include the test, lint and typecheck commands from the constitution, and the TDD rule.
   - Make tasks small and ordered, each naming its AC or G ids. Include tasks to change or remove tests for criteria that changed or were deleted.
   - State what's out of scope, including nearby criteria that belong to other issues.
   - No links the reader must follow to understand the work, other than spec paths for reference.
   - Write it in plain language, as for specs: short active sentences, glossary terms, no jargon. The issue describes a change, so "currently" and "will" are fine here.
3. **Independent review.** Ask the `spec-reviewer` agent to review the change. Give it the capability folder (or component spec) and the full draft issue text, nothing else: don't pass on your reasoning, so its review isn't anchored on yours. Fix every BLOCKER in the spec or the draft and run **Validate** again for spec fixes. A BLOCKER that turns on a choice the interview didn't settle (e.g. a criterion that contradicts a decision, where either could be right) goes back to the interview as an open branch; don't pick the answer while fixing. For SUGGESTIONs, apply the ones you agree with and list the rest for the user. If the agent can't be started, do the review yourself using its checklist in `.claude/agents/spec-reviewer.md`, and tell the user it wasn't independent.
4. Show the user the draft, the duplicate check and the review result, and ask before filing: filing is visible to others.
5. Once the user agrees, commit the spec change on the branch (a message that says what changed), and push the branch. Fill in the draft's **Branch** line with the branch name and its **Spec change** line with the commit hash, then file the issue with its labels and report the link. `/build` opens the pull request once the work is built.

## Rules

- Edit only `specs/glossary.md` (after the user confirms an entry), the capability folder, the component specs the change needs, the other capability specs listed under **Used by** of a component you create or change (to replace moved text with a reference, or keep their criteria in step), and a new folder when the user agrees to a split.
- No tasks, changelog or open-problem list in any spec.
- No production code or tests here; that's `/build`.
- Never merge. Commit only spec files (the ones listed above) on the spec branch.
