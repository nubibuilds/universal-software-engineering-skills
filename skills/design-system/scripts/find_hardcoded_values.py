#!/usr/bin/env python3
"""Find hardcoded colour and length literals in UI source files (read-only).

Usage:
    python3 find_hardcoded_values.py SRC_DIR [--exclude PATH ...] [--ext .css .tsx ...] [--json] [--top N]

Reports colour literals (#hex, rgb()/rgba(), hsl()/hsla()) and length literals
(px, rem, em, dp, sp, pt) outside excluded paths (pass your token files there).
Zero lengths are ignored. Output is grouped by value with counts and locations.
Exit status: 0 on success, 2 on usage error. Never modifies files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_EXT = [".css", ".scss", ".sass", ".less", ".styl", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte",
               ".html", ".astro", ".swift", ".kt", ".java", ".xml", ".dart", ".xaml", ".qml"]
SKIP_DIRS = {"node_modules", "vendor", "dist", "build", "target", ".git", ".venv", "__pycache__", "coverage", ".next", "out"}
HEX = re.compile(r"(?<![\w&/])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b")
FUNC = re.compile(r"\b(?:rgba?|hsla?)\(\s*[^)]*\)")
LENGTH = re.compile(r"(?<![\w.#-])(-?\d*\.?\d+)(px|rem|em|dp|sp|pt)\b")


def scan(root: Path, excludes: list[Path], exts: set[str]):
    found = {"color": defaultdict(list), "length": defaultdict(list)}
    files = 0
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        rp = p.resolve()
        if any(rp == e or e in rp.parents for e in excludes):
            continue
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        files += 1
        rel = p.relative_to(root)
        for i, line in enumerate(lines, 1):
            for m in HEX.finditer(line):
                found["color"][m.group(0).lower()].append(f"{rel}:{i}")
            for m in FUNC.finditer(line):
                found["color"][re.sub(r"\s+", "", m.group(0).lower())].append(f"{rel}:{i}")
            for m in LENGTH.finditer(line):
                if float(m.group(1)) == 0:
                    continue
                found["length"][m.group(1) + m.group(2)].append(f"{rel}:{i}")
    return files, found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Find hardcoded colour and length literals (read-only).")
    ap.add_argument("src", type=Path)
    ap.add_argument("--exclude", type=Path, nargs="*", default=[], help="token files or directories to skip")
    ap.add_argument("--ext", nargs="*", default=DEFAULT_EXT, help="file extensions to scan")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=15, help="values per category to show in text mode")
    args = ap.parse_args(argv)
    if not args.src.is_dir():
        print(f"error: {args.src} is not a directory", file=sys.stderr)
        return 2
    for e in args.exclude:
        if not e.exists():
            print(f"error: exclude path {e} does not exist", file=sys.stderr)
            return 2
    files, found = scan(args.src.resolve(), [e.resolve() for e in args.exclude], {x.lower() for x in args.ext})
    summary = {cat: sorted(({"value": v, "count": len(locs), "locations": locs} for v, locs in vals.items()),
                           key=lambda x: (-x["count"], x["value"])) for cat, vals in found.items()}
    if args.json:
        print(json.dumps({"files_scanned": files, **summary}, indent=2))
        return 0
    print(f"Scanned {files} file(s) under {args.src}")
    for cat, items in summary.items():
        total = sum(x["count"] for x in items)
        print(f"\n{cat}: {total} literal(s), {len(items)} distinct value(s)")
        for x in items[: args.top]:
            locs = ", ".join(x["locations"][:3]) + (" …" if len(x["locations"]) > 3 else "")
            print(f"  {x['value']:<24} ×{x['count']:<4} {locs}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
