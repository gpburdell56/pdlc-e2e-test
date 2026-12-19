#!/usr/bin/env python3
"""Tick checklist boxes in a GitHub issue's body.

Usage: python3 .claude/skills/build/scripts/issue.py tick N PREFIX [PREFIX ...] [--repo OWNER/NAME]

Each PREFIX is the start of a box's text after "- [ ] ", e.g. "(AC2)" or
"Every task". Each must match exactly one open box; a box already ticked is
left as it is. If any PREFIX doesn't match, nothing is changed. Uses the gh CLI;
without --repo, gh uses the current repository.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

OPEN, DONE = "- [ ] ", "- [x] "


def tick(body, prefixes):
    """The body with each prefix's box ticked, and the text of the boxes ticked."""
    lines = body.split("\n")
    ticked = []
    for prefix in prefixes:
        hits = [i for i, line in enumerate(lines) if line.lstrip().startswith(OPEN + prefix)]
        if len(hits) > 1:
            raise ValueError(f"{len(hits)} open boxes start with {prefix!r}; give more of the text")
        if not hits:
            if any(line.lstrip().lower().startswith(DONE + prefix.lower()) for line in lines):
                continue
            raise ValueError(f"no box starts with {prefix!r}")
        i = hits[0]
        indent = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
        lines[i] = indent + DONE + lines[i].lstrip()[len(OPEN):]
        ticked.append(lines[i].lstrip()[len(DONE):])
    return "\n".join(lines), ticked


def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    t = sub.add_parser("tick", help="tick boxes in an issue's checklist")
    t.add_argument("number")
    t.add_argument("prefixes", nargs="+", metavar="PREFIX")
    t.add_argument("--repo")
    a = ap.parse_args()

    repo = ["--repo", a.repo] if a.repo else []
    try:
        body = gh("issue", "view", a.number, *repo, "--json", "body", "--jq", ".body")
        if body.endswith("\n") and not body.endswith("\n\n"):
            body = body[:-1]  # gh adds a newline after the body
        new, ticked = tick(body, a.prefixes)
    except ValueError as e:
        sys.exit(f"issue #{a.number}: {e}; nothing changed")
    except subprocess.CalledProcessError as e:
        sys.exit(f"gh failed: {e.stderr.strip()}")
    if not ticked:
        print("nothing to tick: those boxes are already ticked")
        return
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(new)
    try:
        gh("issue", "edit", a.number, *repo, "--body-file", f.name)
    except subprocess.CalledProcessError as e:
        sys.exit(f"gh failed: {e.stderr.strip()}")
    finally:
        os.remove(f.name)
    for line in ticked:
        print(f"ticked: {line}")


if __name__ == "__main__":
    main()
