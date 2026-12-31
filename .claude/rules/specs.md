---
paths:
  - "specs/**"
---

# Editing specs

- A capability's `spec.md` describes its current state: summary, the components it uses, goals, user journey, acceptance criteria and decisions. Keep them consistent with each other when anything changes.
- **What the code shows stays out:** where files are, signatures, data shapes, internal steps, which test proves what. A spec says what is wanted and why, which the code can't. How to build a change is in its plan. A choice about the build whose reason the code doesn't show is a Decision, and a risk or limit is a Non-goal or a Decision. An older spec with an **Implementation** section loses it when a change touches the spec: what still matters moves to those places.
- No tasks, changelog or open-problem lists in specs. Tasks live only in a change's plan, `specs/plans/<branch>.md`, which exists on its spec branch until `/build` deletes it. History is in git.
- **Open problems** that a change leaves are in `specs/findings.md`, whichever way it was made, under the heading `# Findings`: one line each, `- <NNN-slug>: <what is wrong> — <how to reproduce it>` (`component <name>:` for a component, `no spec (<command or file>):` for something no spec covers: never the name of a capability it isn't about), deleted by the change that fixes it. It has no authority: it says what is wrong, not what is wanted.
- **Glossary:** use the terms in `specs/glossary.md` exactly as written. Never define a term inside a spec; add or change glossary entries only after the user confirms. Each entry has a type (domain term, actor, component) and a one-line definition.
- **Goals:** one line per result people get from using it, not what gets built: **Outcome:**, **Without it:** and **Measured by:**. **Without it:** says how people manage without the capability, so that it stays true once the capability is built; it never describes what the capability does now. It shows only in use, so no test has to prove it and no criterion restates it. Never make up a figure: write "not known" or "not measured". A goal written without these labels gets them when a change touches it.
- **User journey:** numbered steps of the main successful path, each naming its actor and the AC ids it covers, then one line per important alternative or failure path. No system internals.
- Acceptance criteria use Given / When / Then and have ids (AC1, AC2…) that are never reused. Each must be provable by an automated test.
- Choices with more than one reasonable answer go under **Decisions** (D1, D2…) with alternatives and a one-line reason. A choice nobody confirmed is marked at the end of its line, **Assumed for now** (the user put it off, or you chose without asking) or **Assumed (headless)** (nobody could answer), until the user confirms it in words, at any time, such as "confirm D4" or "confirm all of 001": then remove the mark. Merging doesn't confirm it. A record or hand-over lists only the marks its own change added. When a decision changes, edit it in place; the commit message and the plan for the change say what it replaced.
- **Shared components** live in `specs/components/<name>.md`, with guarantees G1, G2… and a **Used by** list. A capability spec names the components it uses and never restates or overrides their behaviour; to change one, revise the component spec first. Create a component when a second capability needs the same behaviour as part of an existing capability, however small: a rule both must follow, such as how a name is shortened, counts even if it is two lines of code. Calling the first capability's public function as a black box is reuse, not sharing; copying or re-implementing part of its behaviour is sharing. Until then the behaviour lives in its capability's criteria; don't create components for reuse that may never happen.
- Specs follow the order of authority in `.claude/rules/pdlc.md`: the constitution, then the glossary, then component specs, then capability specs. A spec never contradicts a layer above it; change the higher layer first.
- Each spec's first heading says what it is: `# Capability NNN: <Name>` (the folder's number) or `# Component: <Name>`. Right under it is its **Summary line**, `Summary: <what it does and for whom>`, on one line: `/spec` routes new work by these lines alone, so a reader must be able to tell from it whether the spec covers an area. Any other file in `specs/`, such as `design.md` for how screens look, has that line too, saying what it covers and when to read it: `check_specs.py --index` lists it, so nobody opens it to find out. The constitution, glossary, findings and plans need none.
- `specs/constitution.md` changes only when the user explicitly approves the change, as shown to them.

## What a criterion covers

A criterion records a behaviour someone had to decide. Tests record the examples that prove it.

- **Rule of thumb:** if changing the behaviour needs a human decision, it belongs in the spec. If it follows from a decision the spec already makes, it lives only in tests.
- **In the spec:** behaviour a user or caller can see. This includes error behaviour that is a product choice, such as rejecting an empty title with a message rather than using `untitled`. It also includes how input is checked at a system boundary.
- **Only in tests:** the examples that pin a criterion down, such as boundary values, unusual characters and each kind of bad input. One criterion usually needs several tests.
- **Nowhere:** internal errors that can't happen. The coding rule says not to handle them, so there is nothing to specify.
- Criteria that differ only in an input value are test cases. Merge them into one criterion that states the rule.

## Writing

Applies to every file in `specs/`: specs, component specs and the glossary.

- **Plain language.** Short sentences in the active voice, one idea per sentence, everyday words. Say who does what: "the **Editor** saves the draft", not "the draft is persisted".
- **No churn narrative.** Say what is, not how it got that way or what changed. Watch for: "previously", "now", "no longer", "we decided", "updated to", "changed from", "originally", "as discussed", "new" (as in "AC3 is new"). History belongs in git. Treat these words as a prompt to look closer, not a ban: "creates a new account" is fine.
- **No jargon.** No buzzwords, internal slang or unexplained abbreviations. If a technical or domain term is truly needed, it must be in `specs/glossary.md`; otherwise use plain words.
- **Exceptions.** Code names (functions, files, fields), written as `code`, are fine where a caller uses them, such as a command or an error's name, and in Decisions. Decisions may name the rejected options and why; that is reasoning, not history. Retros describe what happened, so they may tell the story of the work.
