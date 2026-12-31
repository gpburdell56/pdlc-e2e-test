---
paths:
  - "specs/**"
---

# Grill: interview until settled

`/bootstrap` and `/spec` each interview the user about one subject, and each says what the subject covers. The interview goes on until the subject is settled. It is not a questionnaire: every answer can raise new questions.

## How deep

For something new (a project's setup, a new capability or component), cover the whole subject. For a change to something that has a spec, cover only the questions the change itself opens, and don't revisit what the spec already settles. That may be none: then say so and go on.

## How to interview

- **Know the subject first.** Before asking, read what already answers questions: the repo, `specs/constitution.md`, `specs/glossary.md` and the specs the subject touches. Never ask what these already say; state what you found instead and let the user correct it.
- **Keep a list of open branches.** A branch is a question whose answer would change what gets written. Show the list at the start and update it as you go, so the user sees what is left. An answer may close a branch, open new ones, or both.
- **One question at a time,** the branch that most of the others depend on first. Give a recommended answer with each question and a one-line reason, so the user can simply accept it.
- **Push on vague answers.** If an answer is vague ("it should handle errors"), ask for a concrete case: who, what input, what they see.
- **Use the glossary.** Use its terms exactly. When a new term comes up, propose a glossary entry (term, type, one-line definition) as part of the interview; the skill adds it once the user confirms.
- **Stay in scope.** If a question belongs to another skill's subject, note it for that skill and move on.

## When to stop

Stop when no branch is open. Each branch is either answered, or deferred: the user chose not to decide it now. A deferred branch gets an assumed answer (your recommended one, unless the user picked another), which goes where a settled one would: in a spec under **Decisions**, with its alternatives, marked **Assumed for now**; in the constitution or the glossary, as a line with that mark.

The user can end the interview at any time. Every branch still open is then deferred the same way.

Before writing, list the branches you closed and the ones you deferred in a few lines.

## Headless runs

When nobody can answer (a headless or non-interactive run), don't wait and don't loop. Settle each branch with its recommended answer, write it the same way, marked **Assumed (headless)**, and keep going until no branch is open. The exception is a branch that would go against a recorded reason, or change what an existing glossary entry means: it is never settled by assumption. Leave what it would change as it is, do any safe part of the request, and say what must be known to do the rest (`.claude/rules/change.md`).
