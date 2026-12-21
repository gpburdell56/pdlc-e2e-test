#!/usr/bin/env python3
"""Counts from the session logs of one change, for /retro.

Claude Code keeps each session's log under ~/.claude/projects/<the project's folder,
non-alphanumerics as ->/, with its subagents' logs in <session>/subagents/, and deletes
old ones after a while. Every entry names the git branch the session was on, so the
change's /spec and /build sessions are the ones on its branch, spec/NNN-<change>.

This prints counts only: minutes and tokens per skill run and per /build task, review
rounds with their BLOCKER rules and verdict, blocked commands by their first two
words, and the file names of scripts written on the fly. It never prints file
contents, prompts, messages, commands' arguments or output: the retro is committed
and others read it. It reads only this machine's logs; without them it says so in
one line, and the retro uses the records alone.

The harness's tests/logs.py imports this reader, so every e2e run tests it.

Usage: python3 .claude/skills/retro/scripts/session_stats.py <branch> [--project-dir DIR]
"""
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

# /build's Red: and Green: lines are read as check_specs.py --test-first reads them.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "spec" / "scripts"))
from check_specs import test_lines  # noqa: E402

SKILLS = {"bootstrap", "spec", "build", "retro"}

# The fixed lines (events.md). Each starts its line, after any list marker.
LEAD = r"^[^A-Za-z\n]*"
SIZE = re.compile(LEAD + r"Size: (wording|small|full)\b(?:\s*\(was (wording|small|full)\))?\s*(?:[—–-]+\s*)?(.*)$", re.M)
FINDING = re.compile(LEAD + r"Finding: (.+?)\s*$", re.M)
# The Plan: line of /spec's commit message (the plan it adds) and of /build's record (removed).
PLAN = re.compile(r"(?<![\w-])Plan: (removed )?(specs/plans/[\w.-]+\.md)")
MSG_FILE = re.compile(r"(?:\s-F|--file)[ =]['\"]?([^\s'\";&|]+)")
# What the log records anyway.
COMMAND = re.compile(r"<command-name>/([\w-]+)</command-name>(?:.*?<command-args>(.*?)</command-args>)?", re.S)
MEASURED = re.compile(r"^SIZE (wording|small|full)$", re.M)
# The reasons are the indented list right under the SIZE line, not later output of a chained command.
REASONS = re.compile(r"^SIZE (?:wording|small|full)\n((?:[ \t]+- .+\n?)*)", re.M)
REASON = re.compile(r"^\s+- (.+)$", re.M)
# A resumed subagent (SendMessage) reports back in a task notification, not a tool result.
NOTIFICATION = re.compile(r"<task-notification>.*?<task-id>([^<]+)</task-id>.*?<result>(.*?)</result>", re.S)
BLOCKER = re.compile(r"^\s*BLOCKER (\S+)", re.M)
RULE = re.compile(r"^\s*(BLOCKER|SUGGESTION|FINDING|PROPOSAL) ([\w-]+)", re.M)
TEST_RUN = re.compile(r"\b(?:unittest|pytest|(?:npm|pnpm|yarn) (?:run )?test|go test|cargo test|jest|vitest|make test)\b")
EXIT = re.compile(r"Exit code (\d+)")
TEST_FAILED = re.compile(r"^[\s\d]*(?:FAILED|ERRORS?)\b|^=+ .*\b\d+ (?:failed|errors?)\b|\b\d+ failing\b", re.M)
SUBCOMMANDS = {"git", "gh", "python", "python3", "npm", "pnpm", "yarn", "uv", "pip", "cargo", "go", "make"}
VERDICT = re.compile(r"VERDICT: (.+)")
# Claude Code's own wording when it refuses a tool call (not a command's own errors).
DENIED = re.compile(r"requires? approval|Permission to use \w+ has been denied|can.t be checked before it runs"
                    r"|general rule")
SCRIPT_FILE = re.compile(r"\.(py|sh)$")
REDIRECT = re.compile(r"(?:>|\btee\s+(?:-a\s+)?)\s*([^\s;|&<>]+\.(?:py|sh))\b")


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def _iso(t):
    return datetime.fromtimestamp(t).astimezone().isoformat(timespec="seconds")


def _text(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content or [])


def _load(path):
    out = []
    with open(path) as f:
        lines = f.readlines()
    for line in lines:
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if "timestamp" in d and d.get("type") in ("user", "assistant"):
            out.append(d)
    return out


def _clean(test):
    return test.strip().strip("`").strip()


def _findings(message):
    """The items under a record's Findings: line, without "none"."""
    m = re.search(r"^Findings:[ \t]*\n((?:[ \t]*- .*\n?)*)", message, re.M)
    items = re.findall(r"^[ \t]*- (.+)$", m.group(1), re.M) if m else []
    return len([x for x in items if x.strip().lower() not in ("none", "<none>")])


TOKENS = {"input": "input_tokens", "cache_write": "cache_creation_input_tokens",
          "cache_read": "cache_read_input_tokens", "output": "output_tokens"}


def _add_tokens(total, usage):
    total = total or dict.fromkeys(TOKENS, 0)
    for k, v in usage.items():
        total[k] += v
    return total


def _scan(path, agent=None):
    """(time, event) pairs from one log, in order; skill.run carries no minutes yet.
    Each message's token usage is an internal _usage event, counted once: Claude Code
    repeats a message's usage on every entry it writes for it."""
    events, calls, written, seen, reviewers = [], {}, {}, set(), {}
    cwd = ""

    def add(t, event, source, **fields):
        events.append((t, dict(event=event, source=source, **fields, **({"agent": agent} if agent else {}))))

    def review(t, name, result, tid):
        v = VERDICT.findall(result)
        last = v[-1].strip() if v else ""
        # A reviewer that gates says ready or changes needed; the retro-reviewer gives its counts.
        verdict = (None if not v else "ready" if last.lower().startswith("ready")
                   else last[:40] if re.match(r"\d+ findings?, \d+ proposals?", last) else "changes needed")
        add(t, "review", "log", agent_name=name, verdict=verdict, _tid=tid, _time=t,
            blockers=dict(Counter(r.split(":")[0] for r in BLOCKER.findall(result))),
            rules=list(dict.fromkeys(f"{s} {r}" for s, r in RULE.findall(result))))

    def script(t, p):
        inside = not p.startswith("/") or (cwd and p.startswith(cwd.rstrip("/") + "/"))
        name = os.path.basename(p)
        if SCRIPT_FILE.search(name) and (not inside or name.startswith(".")):
            add(t, "script.written", "log", file=name)

    for d in _load(path):
        t, content = _ts(d["timestamp"]), d.get("message", {}).get("content")
        cwd = cwd or d.get("cwd", "")
        msg = d.get("message") if isinstance(d.get("message"), dict) else {}
        if d["type"] == "assistant" and isinstance(msg.get("usage"), dict):
            key = msg.get("id") or d.get("uuid")
            if key not in seen:
                seen.add(key)
                add(t, "_usage", "log", _u={k: int(msg["usage"].get(v) or 0) for k, v in TOKENS.items()})
        if d["type"] == "user" and agent is None:
            m = COMMAND.search(_text(content) if isinstance(content, str) else "".join(
                b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text"))
            if m and m.group(1) in SKILLS:
                add(t, "skill.run", "log", skill=m.group(1), arguments=(m.group(2) or "").strip()[:60],
                    branch=d.get("gitBranch") or None)
        if d["type"] == "user" and agent is None and isinstance(content, str):
            for m in NOTIFICATION.finditer(content):
                if m.group(1).strip() in reviewers:
                    name, tid = reviewers[m.group(1).strip()]
                    review(t, name, m.group(2), tid)
        if not isinstance(content, list):
            continue
        for b in content:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "text" and d["type"] == "assistant" and agent is None:
                text = b.get("text", "")
                for m in SIZE.finditer(text):
                    add(t, "size.line", "line", size=m.group(1), was=m.group(2), why=m.group(3).strip())
                for m in FINDING.finditer(text):
                    add(t, "finding", "line", text=m.group(1))
            elif b.get("type") == "tool_use":
                i = b.get("input", {}) or {}
                calls[b.get("id")] = (b.get("name"), i)
                if b.get("name") in ("Write", "Edit") and i.get("file_path"):
                    script(t, i["file_path"])
                if b.get("name") == "Write" and i.get("file_path"):
                    written[i["file_path"]] = str(i.get("content", ""))  # for git commit -F
                elif b.get("name") == "Bash":
                    for p in REDIRECT.findall(str(i.get("command", ""))):
                        script(t, p)
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls:
                name, i = calls.pop(b["tool_use_id"])
                result = _text(b.get("content"))
                command = str(i.get("command", ""))
                if b.get("is_error"):
                    if DENIED.search(result):
                        label = command or str(i.get("file_path") or "")
                        add(t, "blocked", "log", tool=name, command=label.splitlines()[0][:80] if label else "")
                    elif name == "Bash" and agent is None:
                        code = EXIT.search(result)
                        if TEST_RUN.search(command):
                            add(t, "test.run", "log", passed=False)
                        else:
                            add(t, "command.failed", "log", command=program(command),
                                exit=int(code.group(1)) if code else None)
                    continue
                if agent is not None:
                    continue
                if name == "Bash" and TEST_RUN.search(command):
                    # Piped through tail, a failing run exits 0: its runner's summary says it failed.
                    add(t, "test.run", "log", passed=not TEST_FAILED.search(result))
                if name == "Bash":
                    # One command may both measure and commit: each is read on its own.
                    if "check_specs.py" in command and "--size" in command:
                        found = MEASURED.findall(result)
                        if found:
                            block = REASONS.findall(result)
                            add(t, "size.measured", "log", size=found[-1],
                                reasons=REASON.findall(block[-1]) if block else [])
                    if re.search(r"\bgit commit\b", command):
                        f = MSG_FILE.search(command)
                        message = command + "\n" + (written.get(f.group(1), "") if f else "")
                        m = PLAN.search(message)
                        if m and m.group(1):
                            add(t, "build.recorded", "log", plan=m.group(2), findings=_findings(message))
                        elif m:
                            add(t, "plan.committed", "log", plan=m.group(2))
                elif name in ("Edit", "Write") and "/specs/plans/" in "/" + str(i.get("file_path", "")).lstrip("/"):
                    # The Red: and Green: lines this edit adds under the plan's tasks.
                    old = set(str(i.get("old_string", "")).splitlines())
                    added = "\n".join(l for l in str(i.get("new_string", i.get("content", ""))).splitlines()
                                      if l not in old)
                    for line in test_lines(added):
                        kind = {"red": "test.red", "once": "test.passed-at-once", "green": "test.green"}[line["kind"]]
                        extra = {k: line[k] for k in ("reason", "broken") if k in line}
                        add(t, kind, "plan", criterion=line["criterion"], test=_clean(line["test"]), **extra)
                    boxes = (str(i.get("new_string", "")).lower().count("[x]")
                             - str(i.get("old_string", "")).lower().count("[x]"))
                    if boxes > 0:
                        plan = str(i["file_path"])
                        plan = "specs/plans/" + plan.split("/specs/plans/", 1)[-1] if "/specs/plans/" in plan else plan
                        add(t, "task.ticked", "log", plan=plan, boxes=boxes)
                elif name in ("Agent", "Task") and str(i.get("subagent_type", "")).endswith("-reviewer"):
                    review(t, i["subagent_type"], result, b["tool_use_id"])
                    agent_id = (d.get("toolUseResult") or {}).get("agentId") if isinstance(
                        d.get("toolUseResult"), dict) else None
                    if agent_id:
                        reviewers[agent_id] = (i["subagent_type"], b["tool_use_id"])
    return events


def program(command):
    """A command as the retro may see it: the program, and its subcommand for git, gh,
    python -m and the like; never its arguments."""
    words = command.split()
    if not words:
        return ""
    first = os.path.basename(words[0])
    if first in SUBCOMMANDS and len(words) > 1 and re.fullmatch(r"-?[a-z][a-z0-9-]*", words[1]):
        return f"{first} {words[1]}"
    return first


def tokens(log):
    """A whole session's tokens, its subagents' included, each message counted once; None if unrecorded."""
    log = Path(log)
    sub = log.with_suffix("") / "subagents"
    total = None
    for p in [log] + (sorted(sub.glob("*.jsonl")) if sub.is_dir() else []):
        for _, e in _scan(p, agent="sub" if p != log else None):
            if e["event"] == "_usage":
                total = _add_tokens(total, e["_u"])
    return total


def extract(log):
    """The events of one session, in order, from its log and its subagents' logs."""
    log = Path(log)
    session = log.stem
    found = _scan(log)
    sub = log.with_suffix("") / "subagents"
    for p in sorted(sub.glob("*.jsonl")) if sub.is_dir() else []:
        meta = p.with_suffix(".meta.json")
        try:
            info = json.loads(meta.read_text()) if meta.exists() else {}
        except ValueError:
            info = {}
        found += [(t, {**e, "_sub": info.get("toolUseId")} if e["event"] == "_usage" else e)
                  for t, e in _scan(p, agent=info.get("agentType", "agent"))]
    found.sort(key=lambda x: x[0])
    if not any(e["event"] == "skill.run" for _, e in found):
        return []
    times = [_ts(d["timestamp"]) for d in _load(log)]
    end = max([t for t, _ in found] + times)
    out, skill, run, rounds, size, usage = [], None, None, Counter(), None, []
    for t, e in found:
        if e["event"] == "_usage":
            # A subagent's tokens count for the run it ran in, and for its review below.
            if run:
                run["tokens"] = _add_tokens(run.get("tokens"), e["_u"])
            if e.get("_sub"):
                usage.append((t, e["_sub"], e["_u"]))
            continue
        if e["event"] == "skill.run":
            if run:
                run["minutes"] = round((t - run["_t"]) / 60, 1)
            skill, rounds, size = e["skill"], Counter(), None
            run = e
            e["_t"] = t
        elif skill is None:
            continue
        if e["event"] == "size.line":
            if size is None or e["was"]:
                e["event"] = "size.stated" if size is None and not e["was"] else "size.switched"
                if e["event"] == "size.switched":
                    e["was"] = e["was"] or size
            elif e["size"] != size:
                e["event"], e["was"] = "size.switched", size
            else:
                continue
            if e["event"] == "size.stated":
                del e["was"]
            size = e["size"]
        if e["event"] == "review":
            e["agent"] = e.pop("agent_name")
            rounds[e["agent"]] += 1
            e["round"] = rounds[e["agent"]]
        e.update(ts=_iso(t), session=session, skill=skill)
        out.append(e)
    if run:
        run["minutes"] = round((end - run["_t"]) / 60, 1)
    # A reviewer's tokens go to the round they were spent in: those after its previous round's report.
    last = {}
    for e in out:
        e.pop("_t", None)
        tid, when = e.pop("_tid", None), e.pop("_time", None)
        if e["event"] == "review" and tid:
            spent = None
            for ut, sub, u in usage:
                if sub == tid and last.get(tid, float("-inf")) < ut <= when:
                    spent = _add_tokens(spent, u)
            last[tid] = when
            if spent:
                e["tokens"] = spent
    keys = ["ts", "session", "skill", "event"]
    return [{**{k: e[k] for k in keys}, **{k: v for k, v in e.items() if k not in keys}} for e in out]




TASK = re.compile(r"^\s*- \[[xX]\] \(([^)]*)\)", re.M)


def task_costs(path):
    """What each task /build ticked took, in order: minutes and tokens (subagents' included)
    from the previous task's tick, or the session's start, to its own; then what came after
    the last one (the review and the record) as "after the tasks". A task is named by the
    ids it starts with; ticking any other box (the Definition of done) is not a task."""
    path = Path(path)
    entries = _load(path)
    if not entries:
        return []
    ticks, calls = [], {}
    for d in entries:
        content = d.get("message", {}).get("content")
        for b in content if isinstance(content, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") in ("Edit", "Write"):
                calls[b.get("id")] = b.get("input") or {}
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in calls and not b.get("is_error"):
                i = calls.pop(b["tool_use_id"])
                if "specs/plans/" not in str(i.get("file_path", "")):
                    continue
                before = set(TASK.findall(str(i.get("old_string", ""))))
                new = [ids for ids in TASK.findall(str(i.get("new_string", i.get("content", "")))) if ids not in before]
                if new:
                    ids = re.findall(r"[A-Z]+\d+", new[0])
                    ticks.append((_ts(d["timestamp"]), "+".join(ids) or new[0]))
    if not ticks:
        return []
    scanned = _scan(path)
    usage = [(t, e["_u"]) for t, e in scanned if e["event"] == "_usage"]
    sub = path.with_suffix("") / "subagents"
    for p in sorted(sub.glob("*.jsonl")) if sub.is_dir() else []:
        usage += [(t, e["_u"]) for t, e in _scan(p, agent="sub") if e["event"] == "_usage"]
    start, end = _ts(entries[0]["timestamp"]), max(_ts(d["timestamp"]) for d in entries)
    bounds = [(start, None)] + ticks + [(max(end, ticks[-1][0]), "after the tasks")]
    out = []
    for (t0, _), (t1, name) in zip(bounds, bounds[1:]):
        spent = None
        for t, u in usage:
            if t0 < t <= t1 or (t == t0 == start):
                spent = _add_tokens(spent, u)
        inside = [e for t, e in scanned if t0 < t <= t1 or (t == t0 == start)]
        out.append({"task": name, "minutes": round((t1 - t0) / 60, 1), "tokens": spent, **facts(inside)})
    return out


def facts(events):
    """What a run or a task wrote, ran and failed, from its events: names and counts only."""
    return {"scripts": list(dict.fromkeys(e["file"] for e in events if e["event"] == "script.written")),
            "tests": ["passed" if e["passed"] else "failed" for e in events if e["event"] == "test.run"],
            "failed": [f"{e['command']} (exit {e['exit']})" if e.get("exit") is not None else e["command"]
                       for e in events if e["event"] == "command.failed"],
            "blocked": [" ".join(e["command"].split()[:2]) or e["tool"] for e in events if e["event"] == "blocked"]}


def _facts(f):
    """The facts of a run or task as text, or "" when there are none."""
    parts = []
    if f.get("scripts"):
        parts.append("scripts: " + ", ".join(f["scripts"]))
    if f.get("tests"):
        parts.append("test runs: " + ", ".join(f["tests"]))
    for key in ("failed", "blocked"):
        if f.get(key):
            parts.append(f"{key}: " + ", ".join(f"{c} ×{n}" if n > 1 else c for c, n in Counter(f[key]).items()))
    return f" ({'; '.join(parts)})" if parts else ""


def incidents(path):
    """The blocked tool calls (each counted once), its subagents' included and named, the
    scripts a session wrote, and its minutes."""
    found = [e for _, e in _scan(path)]
    sub = Path(path).with_suffix("") / "subagents"
    for p in sorted(sub.glob("*.jsonl")) if sub.is_dir() else []:
        meta = p.with_suffix(".meta.json")
        try:
            agent = json.loads(meta.read_text()).get("agentType", "agent") if meta.exists() else "agent"
        except ValueError:
            agent = "agent"
        found += [e for _, e in _scan(p, agent=agent) if e["event"] == "blocked"]
    blocked = [f"{e['agent'] + ' ' if e.get('agent') else ''}{e['tool']}: {e['command']}"
               for e in found if e["event"] == "blocked"]
    scripts = list(dict.fromkeys(e["file"] for e in found if e["event"] == "script.written"))
    times = [_ts(d["timestamp"]) for d in _load(path)]
    minutes = (max(times) - min(times)) / 60 if times else 0.0
    return {"blocked": blocked, "scripts": scripts, "minutes": minutes}



def short(n):
    """A token count for people: 950, 4.2k, 1.3M."""
    n = round(n)
    if n < 1000:
        return str(n)
    if n < 10 ** 6:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return f"{n / 10 ** 6:.1f}".rstrip("0").rstrip(".") + "M"




# The change's sessions and what /retro prints about them.

def project_dir(cwd, home=None):
    """Claude Code's folder for a project's session logs."""
    real = str(Path(cwd).resolve()) if Path(cwd).exists() else str(cwd)
    return Path(home or Path.home()) / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", real)


def sessions(folder, branch):
    """The session logs in folder with an entry on branch, oldest first."""
    folder = Path(folder)
    if not folder.is_dir():
        return []
    found = []
    for p in folder.glob("*.jsonl"):
        entries = _load(p)
        if any(d.get("gitBranch") == branch for d in entries):
            found.append((min(_ts(d["timestamp"]) for d in entries), p))
    return [p for _, p in sorted(found)]


def _tokens(t):
    if not t:
        return "tokens not recorded"
    return (f"{short(t['output'])} output, {short(t['input'] + t['cache_write'])} input, "
            f"{short(t['cache_read'])} cache reads")


def _name(run):
    """/skill and the capability number it was given: never the words of the request."""
    if not run:
        return "/build"
    m = re.match(r"\d{3}\b", run.get("arguments") or "")
    return f"/{run['skill']}" + (f" {m.group()}" if m else "")


def report(paths, branch):
    """The lines /retro reads, counts only."""
    if not paths:
        return [f"No session logs for {branch} on this machine: the retro uses the records only."]
    out = [f"Sessions on {branch} on this machine: {len(paths)}"]
    blocked, scripts = Counter(), Counter()
    for path in paths:
        events = extract(path)
        runs = [e for e in events if e["event"] == "skill.run"]
        for run in runs:
            reviews = [e for e in events if e["event"] == "review" and e["ts"] >= run["ts"]
                       and e["skill"] == run["skill"] and e["session"] == run["session"]]
            by_agent = {}
            for e in reviews:
                by_agent.setdefault(e["agent"], []).append(e)
            parts = []
            for agent, rounds in by_agent.items():
                listed = "; ".join(f"round {n}: {', '.join(r.get('rules') or []) or 'none'}"
                                   for n, r in enumerate(rounds, 1))
                parts.append(f"{agent} {len(rounds)} round{'s' * (len(rounds) != 1)} "
                             f"({listed}), {rounds[-1].get('verdict') or 'no verdict'}")
            name = _name(run)
            later = [r["ts"] for r in runs if r["ts"] > run["ts"]]
            mine = [e for e in events if e["ts"] >= run["ts"] and (not later or e["ts"] < later[0])]
            own = facts(mine) if run["skill"] != "build" or not task_costs(path) else {}
            out.append(f"- {name}: {run.get('minutes', 0):.1f} min, {_tokens(run.get('tokens'))}"
                       + "".join(f"; {p}" for p in parts) + _facts(own))
        tasks = task_costs(path)
        if tasks:
            build = next((r for r in runs if r["skill"] == "build"), None)
            name = _name(build)
            out.append(f"- Tasks of {name}: " + ", ".join(
                f"{t['task']} {t['minutes']:.1f} min "
                f"{short(t['tokens']['output']) + ' output' if t['tokens'] else 'tokens not recorded'}"
                + _facts(t) for t in tasks))
        found = incidents(path)
        blocked.update(" ".join(b.split(": ", 1)[-1].split()[:2]) or b.split(":")[0] for b in found["blocked"])
        scripts.update(found["scripts"])
    out.append("- Blocked commands: " + (", ".join(f"{c} ×{n}" for c, n in sorted(blocked.items())) or "none"))
    out.append("- Scripts written on the fly: " + (", ".join(sorted(scripts)) or "none"))
    return out


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    branch = argv[0]
    folder = Path(argv[argv.index("--project-dir") + 1]) if "--project-dir" in argv else project_dir(os.getcwd())
    print("\n".join(report(sessions(folder, branch), branch)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
