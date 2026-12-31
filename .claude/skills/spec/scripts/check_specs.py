#!/usr/bin/env python3
"""Check the links between specs in a repo that uses the AI PDLC.

Usage: python3 check_specs.py [repo_root]
       python3 check_specs.py --index [repo_root]

Reads specs/glossary.md, specs/NNN-slug/spec.md and specs/components/*.md and
reports broken links between them, and headings that don't say which kind of
spec a file is, one per line:

    ERROR <rule> <path>:<line> <message>
    WARN <rule> <path>:<line> <message>

Exit status: 0 when there are no errors (warnings allowed), 1 when there are
errors, 2 when there is no specs/ folder. Standard library only.

Specs don't say where their code and tests are. Each test's name has the number
of its capability and the id of its criterion (`test_001_ac3_...`), or its
component and guarantee (`test_title_normaliser_g1_...`). Files git knows or
would add are searched for these, except specs/, .claude/, apm_modules/ and
Markdown: a criterion no test names, or a test that names one no spec has, is
a warning. Without git they aren't looked for.

Each spec has a Summary line right under its first heading (`Summary: ...`, one
line); a `## Summary` (or, in a component, `## Purpose`) section instead is a
warning to move it. Any other Markdown file in specs/ needs the line too, except
those every change reads whole (constitution, glossary, findings), READMEs and plans.

With --index, prints one line per capability and component, from their
headings, Summary lines, Components used and Used by, so new work can be routed
without reading every spec:

    INDEX <n> capabilities, <m> components; next folder number <NNN>
    001-slugs: Slugs — <summary> (components: title-normaliser)
    component title-normaliser: Title normaliser — <summary> (used by: 001-slugs)
    file specs/design.md: Design — <summary>

The next folder number is above every number here and on the unmerged branches,
local ones and origin's as of the last fetch.
"""
import re
import subprocess
import sys
from pathlib import Path

CAPABILITY_DIR = re.compile(r"^\d{3}-[\w-]+$")
ID_HEADING = re.compile(r"^###\s+((?:AC|G)\d+)\b", re.M)
DECISION = re.compile(r"^-\s+\*\*(D\d+)\b", re.M)
AC_REF = re.compile(r"\bAC\d+\b")
JOURNEY_ACTOR = re.compile(r"^\d+\.\s+\*\*(.+?)\*\*", re.M)
# What a test's name says it proves: `001_ac3`, `001-AC3`, `title_normaliser_g1`; more ids may follow (`001_ac1_ac2`).
TEST_IDS = r"([-_ ]+{letter}[0-9]+)+"
# Files in specs/ that need no Summary line: every change reads them whole, or the index can't help find them.
READ_WHOLE = {"constitution.md", "glossary.md", "findings.md"}
SPEC_PATH = re.compile(r"specs/[\w./-]+\.md")
MD_LINK = re.compile(r"\]\(([^)\s]+\.md)\)")
COMPONENT_REF = re.compile(r"components/([\w.-]+)\.md")
CAPABILITY_REF = re.compile(r"(\d{3}-[\w-]+)/spec\.md")
FIRST_HEADING = re.compile(r"^#\s+(.*?)\s*$", re.M)
SUMMARY_LINE = re.compile(r"^Summary:[ \t]*(.*?)\s*$", re.M)


class Checker:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.specs = self.root / "specs"
        self.problems = []

    # -- helpers --------------------------------------------------------------
    def report(self, severity, rule, path, line, message):
        self.problems.append((severity, rule, self.rel(path), line, message))

    def rel(self, path):
        try:
            return str(Path(path).resolve().relative_to(self.root))
        except ValueError:
            return str(path)

    @staticmethod
    def strip_comments(text):
        """Remove <!-- --> comments but keep line numbers."""
        return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)

    @staticmethod
    def line_of(text, index):
        return text.count("\n", 0, index) + 1

    @staticmethod
    def section(text, title):
        """Return (start_offset, body) of the '## title' section, or (None, '')."""
        m = re.search(rf"^##\s+{re.escape(title)}\s*$", text, re.M)
        if not m:
            return None, ""
        nxt = re.search(r"^##\s+", text[m.end():], re.M)
        end = m.end() + nxt.start() if nxt else len(text)
        return m.end(), text[m.end():end]

    @staticmethod
    def is_placeholder(s):
        return "<" in s or "NNN" in s or "YYYY" in s

    def resolve(self, ref, base_dir):
        """Resolve a path mentioned in a spec: repo-relative 'specs/...' or relative to the file."""
        if ref.startswith("specs/"):
            return (self.root / ref).resolve()
        return (base_dir / ref).resolve()

    def capability_of(self, path):
        """'001-slugs' if path is specs/001-slugs/spec.md, else None."""
        p = Path(path).resolve()
        if p.name == "spec.md" and p.parent.parent == self.specs.resolve() and CAPABILITY_DIR.match(p.parent.name):
            return p.parent.name
        return None

    # -- loading --------------------------------------------------------------
    def load(self):
        self.capabilities = {}  # name -> (path, text)
        for d in sorted(self.specs.iterdir()):
            if d.is_dir() and CAPABILITY_DIR.match(d.name) and (d / "spec.md").is_file():
                self.capabilities[d.name] = (d / "spec.md", self.strip_comments((d / "spec.md").read_text()))
        self.components = {}  # name -> (path, text)
        comp_dir = self.specs / "components"
        if comp_dir.is_dir():
            for f in sorted(comp_dir.glob("*.md")):
                if f.name.lower() != "readme.md":
                    self.components[f.stem] = (f, self.strip_comments(f.read_text()))
        known = {p for p, _ in [*self.capabilities.values(), *self.components.values()]}
        self.others = {}  # path from the root -> (path, text)
        for f in sorted(self.specs.rglob("*.md")):
            inside = f.relative_to(self.specs)
            if not (f in known or f.name.lower() == "readme.md" or str(inside) in READ_WHOLE or inside.parts[0] == "plans"):
                self.others[f"specs/{inside.as_posix()}"] = (f, self.strip_comments(f.read_text()))
        self.glossary_path = self.specs / "glossary.md"
        self.glossary = []  # (line, term, type, owning)
        if self.glossary_path.is_file():
            text = self.strip_comments(self.glossary_path.read_text())
            for m in re.finditer(r"^\|(.*)\|\s*$", text, re.M):
                cells = [c.strip() for c in m.group(1).split("|")]
                if len(cells) < 2 or not cells[0] or cells[0].lower() == "term" or set(cells[0]) <= set("-: "):
                    continue
                if self.is_placeholder(cells[0]):
                    continue
                owning = cells[3] if len(cells) > 3 else ""
                self.glossary.append((self.line_of(text, m.start()), cells[0], cells[1].lower(), owning))
        self.terms = {t.lower() for _, t, _, _ in self.glossary}

    # -- checks ---------------------------------------------------------------
    def check_numbers(self):
        """Two branches that each took the next free number merge without a git conflict."""
        first = {}
        for name, (path, _) in self.capabilities.items():
            other = first.setdefault(name[:3], name)
            if other != name:
                self.report("ERROR", "ids/capability-number", path, 1,
                            f"{name} has the same number as {other}: give the one not merged yet the next free number")

    def check_ids(self, path, text):
        seen = {}
        for m in list(ID_HEADING.finditer(text)) + list(DECISION.finditer(text)):
            ident = m.group(1)
            line = self.line_of(text, m.start())
            if ident in seen:
                self.report("ERROR", "ids/duplicate", path, line, f"{ident} is defined twice (first on line {seen[ident]})")
            else:
                seen[ident] = line

    def check_reuse(self, path, current_text):
        rel = self.rel(path)
        try:
            log = subprocess.run(["git", "log", "--format=%H", "--reverse", "--", rel], cwd=self.root,
                                 capture_output=True, text=True, check=True).stdout.split()
        except (subprocess.CalledProcessError, FileNotFoundError):
            return
        revisions = []
        for commit in log:
            shown = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=self.root, capture_output=True, text=True)
            revisions.append(self.strip_comments(shown.stdout) if shown.returncode == 0 else "")
        revisions.append(current_text)
        state = {}
        reused = set()
        for rev in revisions:
            ids = {m.group(1) for m in ID_HEADING.finditer(rev)}
            for ident in ids:
                if state.get(ident) == "removed":
                    reused.add(ident)
                state[ident] = "present"
            for ident, s in state.items():
                if s == "present" and ident not in ids:
                    state[ident] = "removed"
        for ident in sorted(reused):
            if state.get(ident) == "present":
                m = re.search(rf"^###\s+{ident}\b", current_text, re.M)
                line = self.line_of(current_text, m.start()) if m else 1
                self.report("ERROR", "ids/reused", path, line,
                            f"{ident} was deleted earlier and is used again; give the criterion a new id")

    def check_heading(self, path, text, kind, number=None):
        """The first heading says what kind of spec this is: 'Capability NNN: Name' or 'Component: Name'."""
        m = FIRST_HEADING.search(text)
        heading = m.group(1) if m else ""
        line = self.line_of(text, m.start()) if m else 1
        if kind == "capability":
            hm = re.match(r"Capability (\d{3}): \S", heading)
            if not hm:
                self.report("ERROR", "heading/capability", path, line,
                            f"first heading should be '# Capability {number}: <Name>', found '# {heading}'")
            elif hm.group(1) != number:
                self.report("ERROR", "heading/capability", path, line,
                            f"heading says capability {hm.group(1)}, but the folder is {number}")
        elif not re.match(r"Component: \S", heading):
            self.report("ERROR", "heading/component", path, line,
                        f"first heading should be '# Component: <Name>', found '# {heading}'")

    def summary(self, text, kind):
        """(summary, how): how is 'line', 'section' (the older ## Summary or ## Purpose) or None."""
        head = text[:m.start()] if (m := re.search(r"^##\s", text, re.M)) else text
        line = SUMMARY_LINE.search(head)
        if line and line.group(1) and not self.is_placeholder(line.group(1)):
            return line.group(1), "line"
        if kind == "file":
            return "", None
        _, body = self.section(text, "Summary" if kind == "capability" else "Purpose")
        body = " ".join(body.strip().split("\n\n")[0].split())  # its first paragraph
        if body and not self.is_placeholder(body):
            return body, "section"
        return "", None

    def check_summary(self, path, text, kind):
        _, how = self.summary(text, kind)
        if how == "section":
            title = "Summary" if kind == "capability" else "Purpose"
            self.report("WARN", "summary/section", path, 1,
                        f"move the ## {title} section to a 'Summary: ...' line right under the first heading")
        elif how is None:
            self.report("ERROR", "summary/missing", path, 1,
                        "no 'Summary: ...' line right under the first heading (one line: what it does and for whom)")

    def name_of(self, text):
        m = FIRST_HEADING.search(text)
        return re.sub(r"^(Capability \d{3}|Component):\s*", "", m.group(1)) if m else ""

    def numbers_on_branches(self):
        """The capability numbers on the local and origin's branches that aren't merged here; none without git."""
        def git(*args):
            r = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
            return r.stdout.splitlines() if r.returncode == 0 else []
        try:
            refs = git("for-each-ref", "--no-merged=HEAD", "--format=%(refname)",
                       "refs/heads", "refs/remotes/origin")
            folders = [f for ref in refs for f in git("ls-tree", "-d", "--name-only", ref, "specs/")]
        except FileNotFoundError:
            return []
        return [int(f[6:9]) for f in folders if CAPABILITY_DIR.match(f[6:])]

    def index(self):
        self.load()
        caps, comps = self.capabilities, self.components
        numbers = [int(n[:3]) for n in caps] + self.numbers_on_branches()
        lines = [f"INDEX {len(caps)} capabilit{'y' if len(caps) == 1 else 'ies'}, "
                 f"{len(comps)} component{'' if len(comps) == 1 else 's'}; "
                 f"next folder number {max(numbers, default=0) + 1:03d}"]
        for name, (_, text) in caps.items():
            used = sorted(self.components_used(text)[0])
            tail = f" (components: {', '.join(used)})" if used else ""
            lines.append(f"{name}: {self.name_of(text)} — {self.summary(text, 'capability')[0] or '(no summary)'}{tail}")
        for name, (_, text) in comps.items():
            _, used_by = self.section(text, "Used by")
            caps_using = [c for c in CAPABILITY_REF.findall(used_by) if not self.is_placeholder(c)]
            tail = f" (used by: {', '.join(caps_using)})" if caps_using else ""
            lines.append(f"component {name}: {self.name_of(text)} — "
                         f"{self.summary(text, 'component')[0] or '(no summary)'}{tail}")
        for name, (_, text) in self.others.items():
            lines.append(f"file {name}: {self.name_of(text)} — {self.summary(text, 'file')[0] or '(no summary)'}")
        return lines

    def check_journey(self, path, text):
        start, body = self.section(text, "User journey")
        defined = {m.group(1) for m in ID_HEADING.finditer(text) if m.group(1).startswith("AC")}
        if start is None:
            return
        referenced = set()
        for m in AC_REF.finditer(body):
            referenced.add(m.group(0))
            if m.group(0) not in defined:
                self.report("ERROR", "journey/unknown-ac", path, self.line_of(text, start + m.start()),
                            f"journey names {m.group(0)}, which is not defined")
        for ident in sorted(defined - referenced, key=lambda s: int(s[2:])):
            m = re.search(rf"^###\s+{ident}\b", text, re.M)
            self.report("ERROR", "journey/uncovered-ac", path, self.line_of(text, m.start()),
                        f"{ident} is not reached from any journey step or alternative")
        for m in JOURNEY_ACTOR.finditer(body):
            term = m.group(1).strip()
            if self.is_placeholder(term):
                continue
            if term.lower() not in self.terms and term.lower().rstrip("s") not in self.terms:
                self.report("ERROR", "glossary/unknown-term", path, self.line_of(text, start + m.start()),
                            f"journey actor '{term}' is not in specs/glossary.md")

    def check_sections(self, path, text):
        start, _ = self.section(text, "Implementation")
        if start is not None:
            self.report("WARN", "impl/section", path, self.line_of(text, start) - 1,
                        "specs have no Implementation section, since the code shows it: move Components used under the "
                        "Summary line and a risk or limit to Non-goals or Decisions, then delete the section")

    def ids_in_tests(self):
        """{(capability number or component, id): (path, line)} for each id a test names; None without git."""
        # owner as a test writes it -> owner as the specs write it
        owners = {name[:3]: name[:3] for name in self.capabilities}
        owners.update({re.sub(r"[-_ ]+", "_", name.lower()): name for name in self.components})
        patterns = ["[0-9]{3,}" + TEST_IDS.format(letter="ac")]
        patterns += [re.sub("_", "[-_ ]+", re.escape(o)) + TEST_IDS.format(letter="g") for o in owners if not o.isdigit()]
        try:
            run = subprocess.run(["git", "grep", "-I", "-i", "-n", "-o", "-E", "--untracked",
                                  *(x for p in patterns for x in ("-e", p)), "--", ".", ":!specs", ":!.claude",
                                  ":!apm_modules", ":!*.md"], cwd=self.root, capture_output=True, text=True)
        except FileNotFoundError:
            return None
        if run.returncode > 1:
            return None
        found = {}
        for m in re.finditer(r"^(.+?):(\d+):(.+?)((?:[-_ ]+(?:ac|g)\d+)+)$", run.stdout, re.M | re.I):
            owner = owners.get(re.sub(r"[-_ ]+", "_", m.group(3).lower()))
            for ident in re.findall(r"(?:ac|g)\d+", m.group(4), re.I) if owner else []:
                found.setdefault((owner, ident.upper()), (m.group(1), int(m.group(2))))
        return found

    def check_tests(self):
        found = self.ids_in_tests()
        if found is None:
            return
        wanted = {}  # (owner, id) -> (path, line)
        for name, (path, text) in [*self.capabilities.items(), *self.components.items()]:
            owner = name[:3] if name in self.capabilities else name
            for m in ID_HEADING.finditer(text):
                wanted[owner, m.group(1)] = (path, self.line_of(text, m.start()))
        for (owner, ident), (path, line) in wanted.items():
            if (owner, ident) not in found:
                example = re.sub(r"[-_ ]+", "_", f"test_{owner}_{ident}_...".lower())
                self.report("WARN", "tests/missing", path, line,
                            f"no test names {owner} {ident}, as {example} would (fine if its work is not built yet)")
        for (owner, ident), (path, line) in found.items():
            if (owner, ident) not in wanted:
                self.report("WARN", "tests/unknown-id", self.root / path, line,
                            f"names {owner} {ident}, which no spec has (fine if the plan removes it)")

    def components_used(self, text):
        m = re.search(r"^\*\*Components used:\*\*(.*)$", text, re.M)
        if not m:
            return {}, 1
        line = self.line_of(text, m.start())
        return {name: line for name in COMPONENT_REF.findall(m.group(1)) if not self.is_placeholder(name)}, line

    def check_components(self):
        uses = {}  # capability -> set of component names
        for cap, (path, text) in self.capabilities.items():
            used, line = self.components_used(text)
            uses[cap] = set(used)
            for name in used:
                if name not in self.components:
                    self.report("ERROR", "component/missing-spec", path, line,
                                f"uses component '{name}', but specs/components/{name}.md does not exist")
                else:
                    cpath, ctext = self.components[name]
                    _, used_by = self.section(ctext, "Used by")
                    if cap not in CAPABILITY_REF.findall(used_by):
                        self.report("ERROR", "component/not-in-used-by", cpath, 1,
                                    f"{cap} uses this component but is not listed under Used by")
        for name, (cpath, ctext) in self.components.items():
            start, used_by = self.section(ctext, "Used by")
            if start is None:
                self.report("ERROR", "component/used-by-mismatch", cpath, 1, "no Used by section")
                continue
            for m in CAPABILITY_REF.finditer(used_by):
                cap = m.group(1)
                line = self.line_of(ctext, start + m.start())
                if self.is_placeholder(cap):
                    continue
                if cap not in self.capabilities:
                    self.report("ERROR", "component/used-by-mismatch", cpath, line,
                                f"Used by lists {cap}, which has no spec")
                elif name not in uses.get(cap, set()):
                    self.report("ERROR", "component/used-by-mismatch", cpath, line,
                                f"Used by lists {cap}, but its spec does not name this component under Components used")

    def check_glossary(self):
        if not self.glossary_path.is_file():
            self.report("ERROR", "glossary/missing", self.glossary_path, 1, "specs/glossary.md does not exist; run /bootstrap")
            return
        defined_components = set()
        for line, term, kind, owning in self.glossary:
            refs = SPEC_PATH.findall(owning) + MD_LINK.findall(owning)
            refs = [r for r in refs if not self.is_placeholder(r)]
            for ref in refs:
                target = self.resolve(ref, self.specs)
                if not target.is_file():
                    self.report("ERROR", "glossary/missing-spec", self.glossary_path, line,
                                f"'{term}' points to {ref}, which does not exist")
                elif target.parent == (self.specs / "components").resolve():
                    defined_components.add(target.stem)
            if kind == "component":
                if not refs:
                    self.report("ERROR", "glossary/component-without-spec", self.glossary_path, line,
                                f"component '{term}' has no spec in specs/components/")
                defined_components.add(term.lower().replace(" ", "-"))
        for name, (cpath, ctext) in self.components.items():
            title = re.search(r"^#\s+Component:\s*(.+)$", ctext, re.M)
            title_term = title.group(1).strip().lower() if title else ""
            kinds = {t.lower(): k for _, t, k, _ in self.glossary}
            if name not in defined_components and kinds.get(title_term) != "component":
                self.report("ERROR", "glossary/component-not-defined", cpath, 1,
                            "this component has no glossary entry of type component")

    def check_terms(self, path, text):
        """A glossary term written in lower case, outside code and links: the rules say to use
        each term exactly as written, so it is either the term, mis-written, or a plain word
        that reads as the term."""
        terms = [term for _, term, _, _ in self.glossary if term[:1].isupper() and not term.isupper()]
        if not terms:
            return
        blank = lambda m: " " * len(m.group(0))
        prose = re.sub(r"`[^`\n]*`|\[[^\]\n]*\]\([^)\n]*\)", blank, text)
        # A term written as it is, also inside a longer one ("Title groups" holds "groups"), is fine.
        for term in sorted((t for _, t, _, _ in self.glossary), key=len, reverse=True):
            prose = re.sub(r"(?<![\w-])" + re.escape(term) + r"(?:s|es)?(?![\w-])", blank, prose)
        reported = set()
        for term in terms:
            lower = term.lower()
            rx = re.compile(r"(?<![\w-])" + re.escape(lower) + r"(?:s|es)?(?![\w-])")
            for m in rx.finditer(prose):
                line = self.line_of(text, m.start())
                if (line, m.group(0)) not in reported:
                    reported.add((line, m.group(0)))
                    self.report("WARN", "glossary/lower-case", path, line,
                                f"'{m.group(0)}' reads as the glossary term '{term}': write it as the term, "
                                "or use a plain word that isn't one")

    def check_links(self):
        files = [p for p, _ in self.capabilities.values()] + [p for p, _ in self.components.values()]
        if self.glossary_path.is_file():
            files.append(self.glossary_path)
        mentions = {}  # capability -> set of capabilities it links to
        for path in files:
            text = self.strip_comments(path.read_text())
            refs = [(m.start(), m.group(0)) for m in SPEC_PATH.finditer(text)]
            refs += [(m.start(), m.group(1)) for m in MD_LINK.finditer(text)]
            for pos, ref in refs:
                if self.is_placeholder(ref) or ref.startswith("http"):
                    continue
                target = self.resolve(ref, path.parent)
                if not target.is_file():
                    if path != self.glossary_path:  # glossary links are reported by check_glossary
                        self.report("ERROR", "links/missing-file", path, self.line_of(text, pos),
                                    f"links to {ref}, which does not exist")
                    continue
                src, dst = self.capability_of(path), self.capability_of(target)
                if src and dst and src != dst:
                    mentions.setdefault(src, set()).add(dst)
        for src, dsts in mentions.items():
            for dst in sorted(dsts):
                if src not in mentions.get(dst, set()):
                    self.report("ERROR", "links/one-way", self.capabilities[src][0], 1,
                                f"links to {dst}, but {dst}'s spec does not link back")

    def run(self):
        self.load()
        self.check_numbers()
        for name, (path, text) in list(self.capabilities.items()):
            self.check_heading(path, text, "capability", name[:3])
            self.check_summary(path, text, "capability")
            self.check_ids(path, text)
            self.check_reuse(path, text)
            self.check_journey(path, text)
            self.check_sections(path, text)
        for path, text in self.components.values():
            self.check_heading(path, text, "component")
            self.check_summary(path, text, "component")
            self.check_ids(path, text)
            self.check_reuse(path, text)
            self.check_sections(path, text)
        for path, text in self.others.values():
            self.check_summary(path, text, "file")
        for path, text in [*self.capabilities.values(), *self.components.values()]:
            self.check_terms(path, text)
        self.check_tests()
        self.check_components()
        self.check_glossary()
        self.check_links()
        return self.problems


def main(argv):
    if len(argv) > 1 and argv[1] == "--index":
        root = Path(argv[2] if len(argv) > 2 else ".")
        if not (root / "specs").is_dir():
            print(f"no specs/ folder in {root.resolve()}", file=sys.stderr)
            return 2
        print("\n".join(Checker(root).index()))
        return 0
    root = Path(argv[1] if len(argv) > 1 else ".")
    if not (root / "specs").is_dir():
        print(f"no specs/ folder in {root.resolve()}", file=sys.stderr)
        return 2
    problems = Checker(root).run()
    for severity, rule, path, line, message in sorted(problems, key=lambda p: (p[2], p[3], p[1])):
        print(f"{severity} {rule} {path}:{line} {message}")
    errors = sum(1 for p in problems if p[0] == "ERROR")
    warnings = len(problems) - errors
    print(f"{errors} error(s), {warnings} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
