#!/usr/bin/env python3
"""Turn the PDLC trace on (the default) or off in this project.

Usage: python3 .claude/skills/bootstrap/scripts/trace_setup.py [--write | --off]

The trace is a list of events about the work (sizes stated and measured, review
verdicts and BLOCKER rules, tests seen failing and passing, workarounds, refused
tool calls, scripts written on the fly, issues and pull requests opened, time
per skill), never file contents or command output. A SessionEnd hook derives it
from each session's log with .claude/skills/retro/scripts/trace.py and keeps it
in .ai-pdlc/trace.jsonl, on this machine only; /retro reads its summary.

Without a flag it prints what it would add and writes nothing. --write adds the
hook to the project's .claude/settings.json (shared with the team; every other
setting is kept) and .ai-pdlc/ to .gitignore. --off removes the hook again for
the whole project. One developer can opt out alone with
{"env": {"AI_PDLC_TRACE": "off"}} in their own .claude/settings.local.json.
"""
import json
import sys
from pathlib import Path

SETTINGS = Path(".claude/settings.json")
GITIGNORE = Path(".gitignore")
HOOK = 'python3 "$CLAUDE_PROJECT_DIR/.claude/skills/retro/scripts/trace.py" hook'
IGNORE = ".ai-pdlc/"


def _groups(settings):
    return settings.setdefault("hooks", {}).setdefault("SessionEnd", [])


def has_hook(settings):
    return any(h.get("command") == HOOK for g in settings.get("hooks", {}).get("SessionEnd", [])
               for h in g.get("hooks", []))


def add(settings):
    if not has_hook(settings):
        _groups(settings).append({"hooks": [{"type": "command", "command": HOOK}]})
    return settings


def remove(settings):
    groups = settings.get("hooks", {}).get("SessionEnd", [])
    for g in groups:
        g["hooks"] = [h for h in g.get("hooks", []) if h.get("command") != HOOK]
    groups[:] = [g for g in groups if g.get("hooks")]
    if "hooks" in settings:
        if not groups:
            settings["hooks"].pop("SessionEnd", None)
        if not settings["hooks"]:
            del settings["hooks"]
    return settings


def main(argv):
    settings = json.loads(SETTINGS.read_text()) if SETTINGS.exists() else {}
    ignored = GITIGNORE.exists() and IGNORE in GITIGNORE.read_text().split()
    if "--off" in argv:
        if not has_hook(settings):
            print("The trace is already off in this project.")
            return 0
        SETTINGS.write_text(json.dumps(remove(settings), indent=2) + "\n")
        print(f"The trace is off: removed the SessionEnd hook from {SETTINGS}. "
              f".ai-pdlc/trace.jsonl, if any, is kept; delete it if it's not wanted.")
        return 0
    if "--write" not in argv:
        print(f"Would add to {SETTINGS}: a SessionEnd hook running\n  {HOOK}" if not has_hook(settings)
              else f"{SETTINGS} already has the trace hook.")
        print(f"Would add to {GITIGNORE}: {IGNORE}" if not ignored else f"{GITIGNORE} already ignores {IGNORE}")
        return 0
    if not has_hook(settings):
        SETTINGS.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS.write_text(json.dumps(add(settings), indent=2) + "\n")
        print(f"Added the trace's SessionEnd hook to {SETTINGS}.")
    if not ignored:
        text = GITIGNORE.read_text() if GITIGNORE.exists() else ""
        GITIGNORE.write_text(text + ("" if not text or text.endswith("\n") else "\n") + IGNORE + "\n")
        print(f"Added {IGNORE} to {GITIGNORE}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
