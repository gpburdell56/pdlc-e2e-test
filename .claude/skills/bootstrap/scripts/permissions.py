#!/usr/bin/env python3
"""The permission rules the PDLC skills need, added to .claude/settings.json.

Usage: python3 .claude/skills/bootstrap/scripts/permissions.py [--github] [--command CMD ...] [--write]

Without --write it only prints the rules it would add. With --write it adds
them to the project's .claude/settings.json (created if missing), keeping every
rule and setting already there; a rule the user already denies is never allowed.
--github adds the gh commands for finding issues and pull requests. --command adds
a project command, such as the test, lint or typecheck command, once per flag.

The deny rules keep the skills' promises: Claude never merges a pull request or
deletes an issue. Prefix rules only match a command that starts that way, so they
are a guard, not a guarantee. No skill rewrites a pushed branch, so force
pushes are denied too.
"""
import argparse
import json
import sys
from pathlib import Path

SETTINGS = Path(".claude/settings.json")

GIT = ["status", "log", "diff", "show", "branch", "fetch", "pull", "switch", "checkout",
       "add", "commit", "push", "rm", "mv", "rev-parse", "merge-base", "ls-files", "ls-tree", "remote"]
SCRIPTS = [".claude/skills/spec/scripts/check_specs.py", ".claude/skills/spec/scripts/open_items.py",
           ".claude/skills/build/scripts/break_run.py", ".claude/skills/retro/scripts/session_stats.py"]
# The project's tracker only receives findings and proposals: /retro files them (creating the
# label first if the repo has none), and only /spec #N reads one; what is open comes from git.
# /retro also lists the package repo's open issues, sends package issues there and comments
# "seen again" on one, after asking.
# /build opens each change's pull request; /spec only for a wording change.
GH = ["auth status", "repo view", "issue view", "issue create", "issue list", "issue comment", "label list",
      "label create", "pr create", "pr list", "pr view"]
DENY = ["git push --force", "git push -f"]
GH_DENY = ["gh pr merge", "gh issue delete", "gh repo delete"]


def bash(prefix):
    return f"Bash({prefix}:*)"


def rules(github, commands):
    """(allow, deny) rules for this project."""
    allow = [bash("git " + c) for c in GIT] + [bash("python3 " + s) for s in SCRIPTS]
    allow += [bash(c.strip()) for c in commands if c.strip()]
    deny = [bash(c) for c in DENY]
    if github:
        allow += [bash("gh " + c) for c in GH]
        deny += [bash(c) for c in GH_DENY]
    return allow, deny


def merge(settings, allow, deny):
    """settings with the rules added, and what was added."""
    perms = settings.setdefault("permissions", {})
    have_allow, have_deny = perms.setdefault("allow", []), perms.setdefault("deny", [])
    added = {"allow": [r for r in allow if r not in have_allow and r not in have_deny],
             "deny": [r for r in deny if r not in have_deny]}
    have_allow += added["allow"]
    have_deny += added["deny"]
    if not have_deny:
        del perms["deny"]
    return settings, added


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--github", action="store_true", help="add the gh rules for GitHub Issues and pull requests")
    ap.add_argument("--command", action="append", default=[], metavar="CMD", help="allow a project command")
    ap.add_argument("--write", action="store_true", help="write .claude/settings.json; without it, only show")
    a = ap.parse_args()

    settings = {}
    if SETTINGS.exists():
        try:
            settings = json.loads(SETTINGS.read_text())
        except json.JSONDecodeError as e:
            sys.exit(f"{SETTINGS} isn't valid JSON ({e}); fix it first, nothing changed")
    settings, added = merge(settings, *rules(a.github, a.command))
    if not added["allow"] and not added["deny"]:
        print(f"{SETTINGS}: nothing to add")
        return
    for kind in ("allow", "deny"):
        for r in added[kind]:
            print(f"+ {kind:5s} {r}")
    if a.write:
        SETTINGS.parent.mkdir(exist_ok=True)
        SETTINGS.write_text(json.dumps(settings, indent=2) + "\n")
        print(f"wrote {SETTINGS}")
    else:
        print(f"(not written: rerun with --write to add these to {SETTINGS})")


if __name__ == "__main__":
    main()
