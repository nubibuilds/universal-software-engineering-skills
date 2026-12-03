#!/usr/bin/env python3
"""Regenerate the catalog tables in docs/specifications/SKILL-CATALOG.md and the README skills table from the registry.

Usage:
    python3 tools/catalog-generator/generate.py --write   # rewrite the generated section
    python3 tools/catalog-generator/generate.py --check   # exit 1 if the section is stale
    python3 tools/catalog-generator/generate.py           # print the generated section
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from usestools import render, repo  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    content = render.render_catalog(repo.load_json(repo.REGISTRY / "catalog.json"),
                                    repo.load_json(repo.REGISTRY / "packs.json"),
                                    repo.load_json(repo.REGISTRY / "compatibility.json"))
    if not (args.write or args.check):
        print(content)
        return 0
    targets = [(repo.CATALOG_DOC, "catalog", content),
               (repo.README_DOC, "skills", render.render_readme_skills(repo.load_json(repo.REGISTRY / "catalog.json")))]
    rc = 0
    for doc, name, body in targets:
        text = doc.read_text(encoding="utf-8")
        new = repo.replace_generated(text, name, body)
        if args.check:
            if new != text:
                print(f"{doc.name} generated section '{name}' is stale; run with --write", file=sys.stderr)
                rc = 1
            else:
                print(f"{doc.name} is up to date")
        elif new != text:
            doc.write_text(new, encoding="utf-8")
            print(f"updated {doc.relative_to(repo.ROOT)}")
        else:
            print(f"{doc.name}: no changes")
    return rc


if __name__ == "__main__":
    sys.exit(main())
