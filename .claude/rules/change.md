# Making a change

A request to change code or a spec is made in one step: spec, tests and code together. When the user types `/spec` or `/build`, its skill replaces steps 1 to 6. This rule doesn't need `pdlc.md`.

1. **Read**, after `git fetch`, `specs/constitution.md`, `specs/glossary.md`, `specs/findings.md` if it exists, and the specs the change touches: `python3 .claude/skills/spec/scripts/check_specs.py --index` lists them. No `specs/` yet? Say `/bootstrap` sets it up, and go on without.
2. **Ask** what the request leaves open and the specs don't answer, where the answer changes what gets built: one question at a time, with a recommendation.
3. **Change** spec, tests and code on a branch: from the default branch, start `change/<a-few-words>`; on any other, stay.
   - The spec first, as `.claude/rules/specs.md` says, with each choice and its reason under **Decisions**, marked **Assumed…** if the user didn't make it. New behaviour that no spec covers gets a new one, from `.claude/skills/spec/assets/spec-template.md`, with the index's next number.
   - Fix a fault listed in `specs/findings.md` if it breaks a goal, criterion or decision you add or change, or ask if that needs a choice.
   - Then, unless only wording changed, a failing test, then the code, as `.claude/rules/coding.md` says.
   - Run `python3 .claude/skills/spec/scripts/check_specs.py` and the constitution's test, lint and typecheck commands.
4. **Write down what you don't fix.** First fix what this change itself made wrong, or ask if the fix goes beyond the request; unanswered, write it down. Any other problem or limit you leave goes in `specs/findings.md`, one line each: `- <NNN-slug>: <what is wrong> — <how to reproduce it>`, or `no spec (<command or file>):` if none covers it. Delete the line of a problem this change fixes.
5. **Commit, then have it reviewed once.** Say in the message what changed and why. Ask the `acceptance-reviewer` agent to review this one-step change. Give it only the branch, the default branch, and the user's request and answers word for word. See each case it reports happen before you act on it; if one doesn't, say so and leave it. Fix each BLOCKER, also an older one, and each SUGGESTION that is right, test first for code, and commit. There is no second review. A BLOCKER that needs a choice is a question for the user; unanswered, it goes in `specs/findings.md`. If the agent can't be started, review it yourself from `.claude/agents/acceptance-reviewer.md` and say it wasn't independent.
6. **Hand over.** Each problem you tell the user about is in `specs/findings.md`, each choice you made for them a marked decision. Push, if there's a remote, and open a pull request as the constitution's **Pull requests** line says. Never merge into the default branch. Tell the user what changed, those choices, what the review found, what you left and why, any fix it hasn't seen, each finding added or touched.

## Bringing a branch up to date

To merge the default branch into a branch, or make two changes work together, follow `.claude/skills/sync/SKILL.md`, review and push included, even without a git conflict.

## A request that goes against a recorded reason

The reason may be in a spec, the glossary, the constitution, a comment, a test or a commit message. Before you change anything it protects, ask: name the reason, who it protects and what would go wrong, with your recommendation. The request alone isn't the answer.

When nobody can answer, make no change that breaks it, not even as an assumption or on a branch. Do any safe part, and say what must be known for the rest. This holds in `/spec` too.

## Commands

Run each command alone, from the project's root, with no `cd`, `;`, `&&`, `|` or `$(…)`: the allow rules match no other form. Read and search files with their tools. Editing with a script file is fine: check the diff.
