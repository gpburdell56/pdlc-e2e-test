#!/usr/bin/env python3
"""The findings and proposals still open for a capability or component, from git.

Usage: python3 .claude/skills/spec/scripts/open_items.py <NNN-slug | component <name>> [--package]

Git holds the state, so it reads the same with any tracker or none. Each `Retro NNN:`
commit ends with Decisions lines, one per finding and proposal:
  Filed: #N <title>   Not filed: <item>   Dismissed: <item> — <reason>   Open: <item>
and a commit that fixes one says `Closes <#N, or the item as the retro wrote it>`.
An item is open from its Filed, Not filed or Open line until a commit closes it or a
later line about it replaces it (a later Dismissed, say). An item belongs to the
capability or component its title starts with (`001-slugs:`, `component cache:`), or
else to the capability of the retro it is in. --package adds the `package:` items.

Reads the commits of HEAD and of the remote's default branch. Prints the open items,
then the dismissed ones (not to raise again unless a change shows something new),
each with the retro it comes from, or "none".
"""
import argparse
import re
import subprocess

DECISION = re.compile(r"^(Filed|Not filed|Dismissed|Open): (.+)$")
PREFIX = re.compile(r"^(component [^:]+|package|\d{3}-[a-z0-9-]+):")
# An item may start with its kind before its title: "finding — package: …", "proposal (package): …".
LEAD = re.compile(r"^(?:finding|proposal)\b\s*(?:\((constitution|package|promote)\))?\s*(?:—|:)?\s*")
CLOSES = re.compile(r"^Closes:? (.+)$", re.M)


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


def revisions():
    revs = ["HEAD"]
    default = git("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD").strip()
    for ref in ([default] if default else []) + ["origin/main", "origin/master"]:
        if git("rev-parse", "-q", "--verify", ref + "^{commit}").strip():
            return revs + [ref]
    return revs


def commits():
    """(short hash, message) of each commit, oldest first."""
    out = git("log", "--reverse", "--format=%h%x1f%B%x1e", *revisions())
    for entry in out.split("\x1e"):
        if "\x1f" in entry:
            h, body = entry.strip("\n").split("\x1f", 1)
            yield h, body.strip()


def decisions(body):
    lines = body.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == "Decisions:")
    except StopIteration:
        return
    for line in lines[start + 1:]:
        m = DECISION.match(line.strip().lstrip("- "))
        if m:
            yield m.group(1), m.group(2).strip()


def key_of(kind, text):
    if kind == "Filed":
        return text.split()[0], text.split(" ", 1)[1] if " " in text else ""
    return None, text.split(" — ")[0].strip() if kind == "Dismissed" else text


def in_scope(title, retro_nnn, scope, package):
    lead = LEAD.match(title)
    if lead:
        title = title[lead.end():]
    m = PREFIX.match(title)
    if m or (lead and lead.group(1) == "package"):
        owner = m.group(1) if m else "package"
        return owner == scope or (package and owner == "package")
    return scope[:3].isdigit() and retro_nnn == scope[:3]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("scope", nargs="+", help="NNN-slug, or component <name>")
    ap.add_argument("--package", action="store_true", help="add the package: items")
    args = ap.parse_args()
    scope = " ".join(args.scope)

    items = {}  # key -> (kind, text, where)
    for h, body in commits():
        for closed in CLOSES.findall(body):
            closed = closed.strip()
            items = {k: v for k, v in items.items() if k != closed and v[3] != closed}
        subject = body.splitlines()[0] if body else ""
        m = re.match(r"^Retro (\d{3}):", subject)
        if not m:
            continue
        for kind, text in decisions(body):
            ident, title = key_of(kind, text)
            if not in_scope(title, m.group(1), scope, args.package):
                continue
            # A later line about the same item replaces the earlier one.
            items = {k: v for k, v in items.items() if k != (ident or title) and v[3] != title}
            items[ident or title] = (kind, text, f"Retro {m.group(1)}, {h}", title)

    open_ = [v for v in items.values() if v[0] != "Dismissed"]
    dismissed = [v for v in items.values() if v[0] == "Dismissed"]
    print(f"Open findings and proposals for {scope}" + (" and the package" if args.package else "") + ":")
    print("\n".join(f"- {k}: {t} ({w})" for k, t, w, _ in open_) or "none")
    print("Dismissed, not to raise again unless a change shows something new:")
    print("\n".join(f"- {k}: {t} ({w})" for k, t, w, _ in dismissed) or "none")


if __name__ == "__main__":
    main()
