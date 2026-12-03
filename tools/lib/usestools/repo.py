"""Repository paths and loaders. All paths are resolved from this file, never from the CWD."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SKILLS = ROOT / "skills"
REGISTRY = ROOT / "registry"
SCHEMAS = REGISTRY / "schemas"
EVALS = ROOT / "evals"
STATE = ROOT / "project" / "state.json"
CATALOG_DOC = ROOT / "docs" / "specifications" / "SKILL-CATALOG.md"
ROADMAP_DOC = ROOT / "docs" / "specifications" / "IMPLEMENTATION-ROADMAP.md"
README_DOC = ROOT / "README.md"

MATURITY_ORDER = ["none", "L0", "L1", "L2", "L3", "L4"]


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def maturity_at_least(value: str, floor: str) -> bool:
    return MATURITY_ORDER.index(value) >= MATURITY_ORDER.index(floor)


def replace_generated(text: str, name: str, content: str) -> str:
    """Replace the block between BEGIN/END GENERATED markers named `name`."""
    begin = f"<!-- BEGIN GENERATED: {name} -->"
    end = f"<!-- END GENERATED: {name} -->"
    if begin not in text or end not in text:
        raise ValueError(f"generated-section markers for '{name}' not found")
    head, rest = text.split(begin, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{begin}\n{content.rstrip()}\n{end}{tail}"
