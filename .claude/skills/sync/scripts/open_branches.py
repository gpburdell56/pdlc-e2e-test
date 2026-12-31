#!/usr/bin/env python3
"""The open branches of changes, and which of them may no longer fit with the default branch.

Usage: python3 .claude/skills/sync/scripts/open_branches.py     (after git fetch --prune)

Lists each unmerged origin/spec/* branch (/spec and /build) and origin/change/* branch (a
one-step change), oldest change first, as planned (it still has its plan, so /build isn't
done) or built, and why it needs a sync, if it does:

    spec/002-hashtags: built, needs a sync
      - conflicts in tests/test_slugify.py
      - number 002 is taken by 002-file-names
      - both sides changed specs/001-slugs/spec.md, textkit/__init__.py
      - each side adds a component: title-splitter here, name-builder there
      - specs/002-hashtags/spec.md uses the component cache, which changed there
    spec/001-length-cap: built, no sign of a clash, read both changes
    change/list-plans: built, merges as it is
    spec/004-tags: replaced by spec/005-tags, delete it once that is merged
    READ spec/001-length-cap
    NEXT /sync spec/002-hashtags

"Here" is the branch, "there" the default branch since the branch left it. Only the first
reason is a git conflict: the others are changes git can merge cleanly into something
wrong. Entries added to the glossary on both sides are no reason on their own.

These signs come from files, so two changes that clash through different files show none.
A branch without a sign merges as it is only when it has all of the default branch. If the
default branch has moved since, only reading both changes tells: READ names those built
branches, oldest first.

A branch is replaced when a commit of another open branch, or of the default branch since
they parted, says `Replaces <branch>`, as /spec and /sync write it. The user deletes it.

NEXT names the oldest built branch that needs a sync, or says there is none. It reads the
remote branches as last fetched, tries each merge without touching any file (git
merge-tree, git 2.38 or later) and changes nothing. With no branch fetched from origin,
such as in a repo without a remote, it reads the local branches instead, against the local
main or master. Standard library only.
"""
import re
import subprocess
import sys

CAPABILITY = re.compile(r"^specs/((\d{3})-[\w-]+)/")
COMPONENT = re.compile(r"^specs/components/([\w.-]+)\.md$")
REPLACES = re.compile(r"^Replaces:? ((?:spec|change)/[\w-]+)", re.M)
SPEC = re.compile(r"^specs/(\d{3}-[\w-]+/spec|components/[\w.-]+)\.md$")


def run(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def git(*args):
    r = run(*args)
    return r.stdout.strip() if r.returncode == 0 else ""


def default_branch():
    """(the default branch, the prefix of the branches to compare): origin's, or this repo's own when origin has none."""
    head = git("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD")
    for ref in [head] if head else ["origin/main", "origin/master"]:
        if git("rev-parse", "-q", "--verify", ref + "^{commit}"):
            return ref, "origin/"
    if git("for-each-ref", "--count=1", "refs/remotes/origin"):
        sys.exit("no default branch found on origin: run git fetch, or git remote set-head origin --auto")
    for ref in ("main", "master"):
        if git("rev-parse", "-q", "--verify", f"refs/heads/{ref}^{{commit}}"):
            return ref, ""
    sys.exit("no default branch found: nothing fetched from origin, and no main or master here")


def changed(base, ref):
    """{path: its status letter} for what changed on ref since base."""
    out = git("diff", "--name-status", "--no-renames", base, ref).splitlines()
    return {path: status for status, path in (line.split("\t", 1) for line in out)}


def conflicts(default, branch):
    """The files a merge of the two would leave in conflict."""
    r = run("merge-tree", "--write-tree", "--name-only", "--no-messages", default, branch)
    if r.returncode not in (0, 1):
        sys.exit(f"git merge-tree failed (it needs git 2.38 or later): {r.stderr.strip()}")
    return r.stdout.split("\n\n")[0].splitlines()[1:] if r.returncode else []


def users(ref, specs, components):
    """(spec, component) for each of these specs that names one of these components."""
    for spec in specs:
        text = git("show", f"{ref}:{spec}")
        for name in components:
            if COMPONENT.match(spec) is None and re.search(rf"components/{re.escape(name)}\.md", text):
                yield spec, name


def reasons(default, branch):
    """(why the branch needs a sync, whether the default branch changed since it left)."""
    base = git("merge-base", default, branch)
    here, there = changed(base, branch), changed(base, default)
    out = []
    files = conflicts(default, branch)
    if files:
        out.append(f"conflicts in {', '.join(files)}")

    folders = {m.group(2): m.group(1) for p in git("ls-tree", "-r", "--name-only", default, "specs/").splitlines()
               if (m := CAPABILITY.match(p))}
    for name, number in sorted({m.groups() for p, s in here.items() if s == "A" and (m := CAPABILITY.match(p))}):
        if folders.get(number, name) != name:
            out.append(f"number {number} is taken by {folders[number]}")

    both = sorted(p for p in here if p in there and p not in files and p != "specs/glossary.md")
    if both:
        out.append(f"both sides changed {', '.join(both)}")

    def components(side, statuses):
        return sorted(m.group(1) for p, s in side.items() if s in statuses and (m := COMPONENT.match(p)))
    added = components(here, "A"), components(there, "A")
    if all(added):
        out.append(f"each side adds a component: {', '.join(added[0])} here, {', '.join(added[1])} there")

    def specs(side):
        return sorted(p for p, s in side.items() if s != "D" and SPEC.match(p))
    for spec, name in users(branch, specs(here), components(there, "AMD")):
        out.append(f"{spec} uses the component {name}, which changed there")
    for spec, name in users(default, specs(there), components(here, "AMD")):
        out.append(f"{spec}, changed there, uses the component {name}, which changed here")
    return out, bool(there)


def main():
    default, prefix = default_branch()
    found = []
    for ref in git("branch", *(["-r"] if prefix else []), "--no-merged", default, "--format=%(refname:short)").splitlines():
        if ref.startswith((f"{prefix}spec/", f"{prefix}change/")):
            first = git("log", "--reverse", "--format=%ct", f"{default}..{ref}").split()
            found.append((int(first[0]) if first else 0, ref))
    if not found:
        print("No open branches.")
    replaced = {old: ref.removeprefix(prefix) for _, ref in found
                for old in REPLACES.findall(git("log", "--format=%B", f"{default}..{ref}"))}
    following, read = None, []
    for _, ref in sorted(found):
        name = ref.removeprefix(prefix)
        if name in REPLACES.findall(git("log", "--format=%B", f"{ref}..{default}")):
            print(f"{name}: replaced by a change on {default}, delete it")
            continue
        if replaced.get(name, name) != name:
            print(f"{name}: replaced by {replaced[name]}, delete it once that is merged")
            continue
        planned = bool(git("ls-tree", "-r", "--name-only", ref, "specs/plans/"))
        why, moved = reasons(default, ref)
        state = "needs a sync" if why else "no sign of a clash" if moved else "merges as it is"
        if state == "no sign of a clash" and not planned:
            state += ", read both changes"
            read.append(name)
        print(f"{name}: {'planned' if planned else 'built'}, {state}")
        for line in why:
            print(f"  - {line}")
        if why and not planned and following is None:
            following = name
    if read:
        print(f"READ {', '.join(read)}")
    print(f"NEXT /sync {following}" if following else "NEXT nothing to sync")


if __name__ == "__main__":
    main()
