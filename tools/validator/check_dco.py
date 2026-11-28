#!/usr/bin/env python3
"""Check Developer Certificate of Origin sign-off on a range of commits (CONTRIBUTING.md, DCO).

Usage:
    python3 tools/validator/check_dco.py BASE HEAD

Every non-merge commit in BASE..HEAD must carry a `Signed-off-by:` trailer whose email
matches the commit author's email (case-insensitive), as `git commit -s` produces.
Exit status: 0 when every commit is signed off, 1 when any is not, 2 on usage or git error.
Read-only: runs `git log` only. Requires git and Python >= 3.10, no third-party packages.
"""
from __future__ import annotations

import re
import subprocess
import sys

_EMAIL = re.compile(r"<([^>]+)>\s*$")
_FMT = "%H%x00%ae%x00%(trailers:key=Signed-off-by,valueonly,separator=%x01)%x1e"


def unsigned_commits(base: str, head: str, cwd: str | None = None) -> tuple[int, list[str]]:
    """Return (number of commits checked, messages for commits that lack a matching sign-off)."""
    out = subprocess.run(["git", "log", "--no-merges", f"--format={_FMT}", f"{base}..{head}"],
                         capture_output=True, text=True, check=True, cwd=cwd).stdout
    checked, bad = 0, []
    for record in out.split("\x1e"):
        record = record.strip("\n")
        if not record:
            continue
        sha, author_email, trailers = record.split("\x00")
        checked += 1
        signers = {m.group(1).lower() for t in trailers.split("\x01") if (m := _EMAIL.search(t.strip()))}
        if author_email.lower() not in signers:
            bad.append(f"commit {sha[:12]} (author {author_email}) has no matching 'Signed-off-by' trailer; amend it with 'git commit -s'")
    return checked, bad


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        checked, bad = unsigned_commits(args[0], args[1])
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"error: git log failed: {getattr(e, 'stderr', '') or e}", file=sys.stderr)
        return 2
    for msg in bad:
        print(f"ERROR   {msg}")
    print(f"{checked - len(bad)} of {checked} commit(s) signed off")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
