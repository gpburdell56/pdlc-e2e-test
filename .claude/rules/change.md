# Making a change

A request to change the code or a spec is made in one step, in this session: spec, tests and code together, with no command and no plan. `/spec` then `/build` is the route in two steps, for when the user types it; its skills then replace steps 1 to 6. This rule doesn't need `pdlc.md`.

1. **Read**, after `git fetch`, `specs/constitution.md`, `specs/glossary.md`, `specs/findings.md` if it exists, and the specs the change touches: `python3 .claude/skills/spec/scripts/check_specs.py --index` lists them. No `specs/` yet? Say `/bootstrap` sets it up, and do the rest without the spec.
2. **Ask** what the request leaves open and the specs don't answer, where the answer changes what gets built: one question at a time, with a recommendation.
3. **Change** spec, tests and code on a branch: from the default branch, start `change/<a-few-words>`; on any other, stay.
   - The spec first, as `.claude/rules/specs.md` says, with each choice and its reason under **Decisions**. New behaviour that no spec covers gets a new one, from `.claude/skills/spec/assets/spec-template.md`, with the index's next number.
   - Then, unless only wording changed, a failing test, then the code, as `.claude/rules/coding.md` says.
   - Run `python3 .claude/skills/spec/scripts/check_specs.py` and the constitution's test, lint and typecheck commands.
4. **Write down what you don't fix.** A problem or limit you or the user notice and leave goes in `specs/findings.md`, one line each: `- <NNN-slug>: <what is wrong> — <how to reproduce it>`, or `no spec (<command or file>):` when no spec covers it. Delete the line of a problem this change fixes.
5. **Commit, then have it reviewed once.** Say in the message what changed and why. Ask the `acceptance-reviewer` agent to review this one-step change. Give it only the branch, the default branch, and the user's request and answers word for word. See each case it reports happen before you act on it; if one doesn't, say so and leave it. Fix each BLOCKER, also one that was there before, with a failing test first if it is in the code, and commit. There is no second review. A BLOCKER that needs a choice is a question for the user; without an answer, it goes in `specs/findings.md`. If the agent can't be started, review it yourself from `.claude/agents/acceptance-reviewer.md` and say it wasn't independent.
6. **Hand over.** Each problem you are about to tell the user about has its line in `specs/findings.md`. Push, and open a pull request as the constitution's **Pull requests** line says. Never merge into the default branch. Tell the user what changed, each choice you made for them, what the review found, any fix it hasn't seen, and each finding.

## Bringing a branch up to date

Asked to merge the default branch into a branch, or to make two changes work together, follow `.claude/skills/sync/SKILL.md`, its review and push included, even when git shows no conflict.

## A request that goes against a recorded reason

The reason may be in a spec, the glossary, the constitution, a comment, a test or a commit message. Before you change anything it protects, ask: name the reason, who it protects and what would go wrong, and give your recommendation. The request alone is not the answer.

When nobody can answer, make no change that breaks it, not even as an assumption or on a branch. Do the part of the request that is safe, if there is one, and say what must be known to do the rest. This holds in `/spec` too.

## Commands

Run each command on its own, from the project's root, with no `cd`, `;`, `&&`, `|` or `$(…)`: the project's allow rules match no other form. Read, search and edit files with the tools for it, not with a script.
