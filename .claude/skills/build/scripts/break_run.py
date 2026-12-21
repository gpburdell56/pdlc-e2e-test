#!/usr/bin/env python3
"""Break the code, run a test, and restore the code whatever happens.

Usage: python3 .claude/skills/build/scripts/break_run.py [-e] [--timeout SECONDS] FILE OLD NEW -- TEST COMMAND...

For a test that passed at once: /build sees it fail another way, by removing the
behaviour it covers. This replaces OLD, which must occur exactly once in FILE, with
NEW (empty removes it), runs the test command under a timeout (default 60 seconds; a
hang counts as failing), then puts FILE back byte for byte, also when the run errors,
hangs or is interrupted. With -e, \\n and \\t in OLD and NEW stand for a new line and a
tab (\\\\ for a backslash), for a break of several lines. It prints what the test
printed, its last lines, and:

  BROKEN: the test failed (exit N)           exit 0: the break makes the test fail
  BROKEN: the test timed out after Ns        exit 0: a hang counts as failing
  NOT BROKEN: the test passed with the break exit 1: the test proves nothing yet
  RESTORED FILE

Exit 2, with FILE unchanged, when OLD isn't there exactly once or no test command is given.
Run the test again afterwards, with the test command, to show the restore took.
"""
import argparse
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

TAIL = 30


def main(argv):
    if "--" not in argv or not argv[argv.index("--") + 1:]:
        print("break_run.py: give the test command after --", file=sys.stderr)
        return 2
    cut = argv.index("--")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("-e", action="store_true", help="read \\n, \\t and \\\\ in OLD and NEW")
    ap.add_argument("file")
    ap.add_argument("old")
    ap.add_argument("new")
    args, command = ap.parse_args(argv[:cut]), argv[cut + 1:]
    if args.e:
        unescape = lambda s: re.sub(r"\\([nt\\])", lambda m: {"n": "\n", "t": "\t", "\\": "\\"}[m.group(1)], s)
        args.old, args.new = unescape(args.old), unescape(args.new)

    path = Path(args.file)
    original = path.read_bytes()
    text = original.decode()
    if text.count(args.old) != 1:
        print(f"break_run.py: OLD must occur exactly once in {args.file} (found {text.count(args.old)}); "
              "nothing changed", file=sys.stderr)
        return 2
    st = path.stat()
    try:
        path.write_text(text.replace(args.old, args.new), encoding="utf-8")
        # A later mtime, so a cached compiled copy of the unbroken file isn't used.
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                start_new_session=True)
        try:
            out, _ = proc.communicate(timeout=args.timeout)
            code, hung = proc.returncode, False
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            out, _ = proc.communicate()
            code, hung = None, True
    finally:
        path.write_bytes(original)
        os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
    lines = (out or "").rstrip("\n").splitlines()
    if lines:
        print("\n".join(lines[-TAIL:]))
    if hung:
        print(f"BROKEN: the test timed out after {args.timeout:g}s (a hang counts as failing)")
    elif code:
        print(f"BROKEN: the test failed (exit {code})")
    else:
        print("NOT BROKEN: the test passed with the break")
    print(f"RESTORED {args.file}")
    return 0 if hung or code else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
