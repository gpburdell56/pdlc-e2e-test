# Trace events

What the PDLC trace records, and where each event comes from. Claude Code's
session log is the one record of a session; `scripts/trace.py` reads it at the end
of each session and writes these events to `.ai-pdlc/trace.jsonl` (gitignored). A
`line` event comes from a fixed line a skill writes in its visible output, which
the user sees too; a `log` event from what the session log records anyway. The
trace holds only the fields below, never file contents or command output.

`/retro` reads the trace's summary; `trace.py check` checks a trace against the
**Required events** of the path each change took. A wording change without pull
requests has no `pr.opened`, so it shows as *not checked*.

## Events

| Event | Source | Fields | Written by |
|---|---|---|---|
| `skill.run` | log: the skill's command, with the session's first and last timestamps, and the branch it ran on | skill, arguments, branch, minutes, tokens (the run's messages and its subagents', each counted once: input, cache writes, cache reads, output) | any |
| `size.stated` | line: `Size: ` (the size line) | size, why | /idea, /spec |
| `size.measured` | log: `SIZE <size>` from `check_specs.py --size` | size, reasons | /spec |
| `size.switched` | line: `(was ` (a new size line after the measure grew) | size, was, why | /spec |
| `review` | log: a reviewer agent's report (`BLOCKER <rule>` lines and `VERDICT:`) | agent, round, verdict, BLOCKERs by rule, tokens (the reviewer's own log) | /spec, /build |
| `plan.committed` | log: a `git commit` whose message has a `Plan: specs/plans/…` line (the spec change and its plan) | plan | /spec |
| `test.red` | line: `Red: (` (the criterion id, the test, why it fails) | criterion, test | /build |
| `test.passed-at-once` | line: `passed at once —` (and the earlier work that covers it) | criterion, test | /build |
| `test.green` | line: `Green: (` (the criterion id and the test) | criterion, test | /build |
| `task.ticked` | log: an edit to a plan in `specs/plans/` that ticks boxes | plan, boxes | /build |
| `workaround` | line: `Workaround: ` (what was needed → what was done instead) | text | /build |
| `blocked` | log: a tool call refused for permission | tool, command | any |
| `script.written` | log: a `.py` or `.sh` file written outside the project, or hidden in it | file | any |
| `finding` | line: `Finding: ` (a problem the plan doesn't cover, and how to reproduce it) | text | /build |
| `build.recorded` | log: a `git commit` whose message has a `Plan: removed specs/plans/…` line (the record) | plan, findings | /build |
| `pr.opened` | line: `Pull request: ` (the link to the pull request opened or marked ready) | number | /spec, /build |
| `issue.filed` | line: `Filed: ` (the link to a finding issue filed) | number | /retro |

## Required events

The events each path must produce, in order. A missing one is reported as *not
checked*, never as passed.

| Path | Skill | Events, in order |
|---|---|---|
| wording | /spec | `skill.run` → `size.stated` → `size.measured` → `pr.opened` |
| small | /spec | `skill.run` → `size.stated` → `size.measured` → `review` → `plan.committed` |
| full | /spec | `skill.run` → `size.stated` → `size.measured` → `review` → `plan.committed` |
| any | /idea | `skill.run` → `size.stated` |
| any | /build | `skill.run`, then per task: `test.red` or `test.passed-at-once` → `test.green` → `task.ticked`; then `review` → `build.recorded` |
| any | /retro | `skill.run` |
| any | /bootstrap | `skill.run` |
