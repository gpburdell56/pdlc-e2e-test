#!/usr/bin/env python3
"""The PDLC trace: events derived from Claude Code's session logs.

The session log is the one record of a session. This script reads it (and its
subagents' logs), finds the fixed lines the skills write and the facts the log
records anyway, and keeps them as events in .ai-pdlc/trace.jsonl, as
../events.md describes. It keeps only the events' fields, never file contents
or command output. A session with no PDLC skill in it adds nothing.

Usage: trace.py hook                         from a SessionEnd hook: reads the hook's
                                             JSON on stdin; never fails the session
       trace.py extract LOG... [--trace F]   record these sessions' events
       trace.py check [--trace F] [--since YYYY-MM-DD] [--session ID...]
                                             each skill run against the events its
                                             path requires; exit 1 if any are missing
       trace.py summary [--trace F] [--since YYYY-MM-DD]
                                             counts and patterns for /retro

F defaults to .ai-pdlc/trace.jsonl in the current folder. Standard library only.
"""
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENTS_MD = HERE.parent / "events.md"
TRACE = Path(".ai-pdlc") / "trace.jsonl"
SKILLS = {"bootstrap", "idea", "spec", "build", "retro"}

# The fixed lines (events.md). Each starts its line, after any list marker.
LEAD = r"^[^A-Za-z\n]*"
SIZE = re.compile(LEAD + r"Size: (wording|small|full)\b(?:\s*\(was (wording|small|full)\))?\s*(?:[—–-]+\s*)?(.*)$", re.M)
RED = re.compile(LEAD + r"Red: \(([^)]+)\) (.+?) (fails|passed at once)\b[:\s—–-]*(.*)$", re.M)
GREEN = re.compile(LEAD + r"Green: \(([^)]+)\) (.+?)\s*$", re.M)
WORKAROUND = re.compile(LEAD + r"Workaround: (.+?)\s*$", re.M)
FINDING = re.compile(LEAD + r"Finding: (.+?)\s*$", re.M)
FILED = re.compile(LEAD + r"Filed: (\S+)", re.M)
PULL = re.compile(LEAD + r"Pull request: (\S+)", re.M)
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


def _number(link, kind):
    m = re.search(rf"/{kind}/(\d+)", link)
    return int(m.group(1)) if m else None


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
        verdict = ("ready" if v[-1].strip().lower().startswith("ready") else "changes needed") if v else None
        add(t, "review", "log", agent_name=name, verdict=verdict, _tid=tid, _time=t,
            blockers=dict(Counter(r.split(":")[0] for r in BLOCKER.findall(result))))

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
                for m in RED.finditer(text):
                    kind = "test.red" if m.group(3) == "fails" else "test.passed-at-once"
                    add(t, kind, "line", criterion=m.group(1).strip(), test=_clean(m.group(2)),
                        reason=m.group(4).strip())
                for m in GREEN.finditer(text):
                    add(t, "test.green", "line", criterion=m.group(1).strip(), test=_clean(m.group(2)))
                for m in WORKAROUND.finditer(text):
                    add(t, "workaround", "line", text=m.group(1))
                for m in FINDING.finditer(text):
                    add(t, "finding", "line", text=m.group(1))
                for m in FILED.finditer(text):
                    add(t, "issue.filed", "line", number=_number(m.group(1), "issues"))
                for m in PULL.finditer(text):
                    add(t, "pr.opened", "line", number=_number(m.group(1), "pull"))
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
                    continue
                if agent is not None:
                    continue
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
                elif name == "Edit" and "/specs/plans/" in "/" + str(i.get("file_path", "")).lstrip("/"):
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


def read(trace):
    trace = Path(trace)
    if not trace.exists():
        return []
    out = []
    for line in trace.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def record(log, trace=TRACE):
    """Write a session's events to the trace, replacing any it had; returns how many."""
    events = extract(log)
    session = Path(log).stem
    trace = Path(trace)
    kept = [e for e in read(trace) if e.get("session") != session]
    if not events and len(kept) == len(read(trace)):
        return 0
    trace.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted(kept + events, key=lambda e: e["ts"])
    tmp = trace.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in rows))
    tmp.replace(trace)
    return len(events)


def _root(cwd):
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True, text=True)
    return Path(r.stdout.strip() or cwd)


def hook(stdin):
    if os.environ.get("AI_PDLC_TRACE", "").lower() == "off":  # this developer opted out
        return 0
    cwd = os.getcwd()
    try:
        data = json.loads(stdin)
        cwd = data.get("cwd") or cwd
        record(data["transcript_path"], _root(cwd) / TRACE)
    except Exception as e:  # never fail the session; leave a note instead
        log = Path(cwd) / ".ai-pdlc" / "trace.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M} trace.py hook: {type(e).__name__}: {e}\n")
    return 0


# Checking against Required events in events.md.

def required(text=None):
    """{(path, skill): {"steps": [[alternatives]...], "per task": [[alternatives]...]}}"""
    text = text if text is not None else EVENTS_MD.read_text()
    m = re.search(r"^## Required events\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    out = {}
    for line in (m.group(1) if m else "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[1].startswith("/"):
            continue
        steps, per_task = [], []
        for part in cells[2].split(";"):
            part = part.strip()
            target = steps
            if "per task:" in part:
                before, part = part.split("per task:", 1)
                steps += [re.findall(r"`([^`]+)`", x) for x in re.split(r"→|,", before) if "`" in x]
                target = per_task
            part = re.sub(r"^then\s+", "", part)
            target += [re.findall(r"`([^`]+)`", x) for x in re.split(r"→|,", part) if "`" in x]
        out[(cells[0], cells[1].lstrip("/"))] = {"steps": steps, "per task": per_task}
    return out


def _runs(events):
    """Each skill run's events: [(run event, [its events])]"""
    runs = []
    for e in events:
        if e["event"] == "skill.run":
            runs.append((e, [e]))
        elif runs and e["session"] == runs[-1][0]["session"]:
            runs[-1][1].append(e)
    return runs


def check(events, req=None):
    req = req or required()
    out = []
    for run, evs in _runs(events):
        skill = run["skill"]
        sizes = [e["size"] for e in evs if e["event"] in ("size.stated", "size.switched")]
        path = sizes[-1] if sizes else None
        rule = req.get((path, skill)) or req.get(("any", skill))
        if rule is None and path is None:
            out.append(dict(session=run["session"], skill=skill, arguments=run["arguments"], path="?",
                            missing=["size.stated, so the path is unknown"]))
            continue
        if rule is None:
            path = path or "any"
            out.append(dict(session=run["session"], skill=skill, arguments=run["arguments"], path=path,
                            missing=[f"no Required events for {path} /{skill}"]))
            continue
        path = path if (path, skill) in req else "any"
        names = [e["event"] for e in evs]
        missing, last, last_name = [], -1, None
        for alts in rule["steps"]:
            pos = [names.index(a) for a in alts if a in names]
            if not pos:
                missing.append(" or ".join(alts))
                continue
            # Each step against the one before it, so one late step is reported once.
            if min(pos) < last:
                missing.append(f"out of order: {' or '.join(alts)} before {last_name}")
            last, last_name = min(pos), " or ".join(alts)
        if rule["per task"]:
            first = [a for a in rule["per task"][0]]
            for alts in rule["per task"]:
                if not any(a in names for a in alts):
                    missing.append(" or ".join(alts))
            seen = set()
            for e in evs:
                if e["event"] in first:
                    seen.add(e.get("criterion"))
                elif e["event"] == "test.green" and e.get("criterion") not in seen:
                    missing.append(f"green without a failing test first: {e.get('criterion')}")
        out.append(dict(session=run["session"], skill=skill, arguments=run["arguments"], path=path,
                        missing=missing))
    return out


def short(n):
    """A token count for people: 950, 4.2k, 1.3M."""
    n = round(n)
    if n < 1000:
        return str(n)
    if n < 10 ** 6:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return f"{n / 10 ** 6:.1f}".rstrip("0").rstrip(".") + "M"


def _per(tokens, unit):
    n = len(tokens)
    avg = {k: sum(t[k] for t in tokens) / n for k in tokens[0]}
    return (f"{short(avg['output'])} output, {short(avg['input'] + avg['cache_write'])} input, "
            f"{short(avg['cache_read'])} cache reads per {unit} ({n} {unit}{'s' * (n != 1)})")


def _since(events, since):
    return [e for e in events if not since or e["ts"][:10] >= since]


def summary(events, since=None):
    events = _since(events, since)
    runs = _runs(events)
    if not runs:
        return "No PDLC skill runs in the trace" + (f" since {since}." if since else ".")
    lines = ["## Trace summary" + (f" since {since}" if since else ""), "",
             f"From {len(runs)} skill runs in {len({r['session'] for r, _ in runs})} sessions "
             f"({events[0]['ts'][:10]} to {events[-1]['ts'][:10]}).", "", "**Skill runs**"]
    by_skill = defaultdict(list)
    for r, _ in runs:
        by_skill[r["skill"]].append(r.get("minutes") or 0)
    for s, mins in by_skill.items():
        lines.append(f"- /{s}: {len(mins)} run{'s' * (len(mins) != 1)}, {sum(mins):g} min")

    lines += ["", "**Tokens** (averages; input includes cache writes, cache reads cost far less)"]
    per_skill, per_agent = defaultdict(list), defaultdict(list)
    for r, evs in runs:
        if r.get("tokens"):
            per_skill[r["skill"]].append(r["tokens"])
        for e in evs:
            if e["event"] == "review" and e.get("tokens"):
                per_agent[e["agent"]].append(e["tokens"])
    lines += [f"- /{s}: {_per(t, 'run')}" for s, t in per_skill.items()]
    lines += [f"- {a}: {_per(t, 'round')}" for a, t in per_agent.items()]
    if not per_skill:
        lines.append("- not recorded")

    lines += ["", "**Changes** (match these branches to the records in git)"]
    branches = defaultdict(list)
    for r, _ in runs:
        if r.get("branch") and "/" + r["skill"] not in branches[r["branch"]]:
            branches[r["branch"]].append("/" + r["skill"])
    lines += [f"- {b}: {', '.join(s)}" for b, s in branches.items()] or ["- no branch recorded"]
    count = Counter(e["event"] for e in events)
    lines.append(f"- Plans committed: {count['plan.committed']}; builds recorded: {count['build.recorded']}")
    lines.append(f"- Findings noted: {count['finding']}; filed: {count['issue.filed']}")

    lines += ["", "**Sizes**"]
    spec = [evs for r, evs in runs if r["skill"] == "spec"]
    pairs = []
    for evs in spec:
        st = next((e["size"] for e in evs if e["event"] == "size.stated"), None)
        me = [e["size"] for e in evs if e["event"] == "size.measured"]
        sw = any(e["event"] == "size.switched" for e in evs)
        if st and me:
            pairs.append((st, me[-1], sw))
    order = ["wording", "small", "full"]
    lines.append(f"- Stated size matched the measure: {sum(s == m for s, m, _ in pairs)} of {len(pairs)}")
    larger = [(s, m, sw) for s, m, sw in pairs if order.index(m) > order.index(s)]
    if larger:
        lines.append(f"- Measured larger than stated: {len(larger)} (switched to the larger process: "
                     f"{sum(sw for *_, sw in larger)})")

    lines += ["", "**Reviews**"]
    agents = defaultdict(lambda: {"runs": set(), "rounds": 0, "blockers": Counter()})
    for i, (r, evs) in enumerate(runs):
        for e in evs:
            if e["event"] == "review":
                a = agents[e["agent"]]
                a["runs"].add(i)
                a["rounds"] += 1
                a["blockers"].update(e.get("blockers") or {})
    for name, a in agents.items():
        b = ", ".join(f"{k} ×{v}" for k, v in a["blockers"].most_common()) or "none"
        n = len(a["runs"])
        lines.append(f"- {name}: {n} run{'s' * (n != 1)}, {a['rounds']} round{'s' * (a['rounds'] != 1)}; BLOCKERs: {b}")
    if not agents:
        lines.append("- none")

    lines += ["", "**Test first**"]
    red = passed = never = 0
    for r, evs in runs:
        seen = {}
        for e in evs:
            if e["event"] in ("test.red", "test.passed-at-once"):
                seen[e["criterion"]] = e["event"]
            elif e["event"] == "test.green":
                kind = seen.get(e["criterion"])
                red += kind == "test.red"
                passed += kind == "test.passed-at-once"
                never += kind is None
    total = red + passed + never
    lines.append(f"- Tests seen failing before passing: {red} of {total}; passed at once: {passed}; "
                 f"never seen failing: {never}")

    lines += ["", "**Workarounds**"]
    wk = [e["text"] for e in events if e["event"] == "workaround"]
    lines += [f"- {w}" for w in wk] or ["- none"]
    blocked = [e for e in events if e["event"] == "blocked"]
    scripts = Counter(e["file"] for e in events if e["event"] == "script.written")
    lines.append(f"- Blocked tool calls: {len(blocked)}")
    lines.append("- Scripts written on the fly: " + (", ".join(
        f"{n} ×{c}" if c > 1 else n for n, c in sorted(scripts.items())) or "none"))

    lines += ["", "**Not checked** (events the path requires that the trace doesn't show)"]
    gaps = [(r, m) for r in check(events) for m in r["missing"]]
    lines += [f"- /{r['skill']} {r['arguments']}: {m}".replace(" :", ":") for r, m in gaps] or ["- none"]
    return "\n".join(lines)


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[1], argv[2:]
    trace = Path(_arg(rest, "--trace", TRACE))
    since = _arg(rest, "--since")
    if cmd == "hook":
        return hook(sys.stdin.read())
    if cmd == "extract":
        logs = [a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or rest[i - 1] != "--trace")]
        for log in logs:
            print(f"{log}: {record(log, trace)} events")
        return 0
    if cmd == "check":
        sessions = {rest[i + 1] for i, a in enumerate(rest[:-1]) if a == "--session"}
        events = [e for e in _since(read(trace), since) if not sessions or e["session"] in sessions]
        results = check(events)
        for r in results:
            status = "ok  " if not r["missing"] else "MISS"
            print(f"{status} /{r['skill']} {r['arguments']} ({r['path']}, session {r['session'][:8]})"
                  + "".join(f"\n       not checked: {m}" for m in r["missing"]))
        return 1 if any(r["missing"] for r in results) else 0
    if cmd == "summary":
        print(summary(read(trace), since))
        return 0
    print(f"unknown command {cmd}\n{__doc__}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
