#!/usr/bin/env python3
"""Read-only USES project status report.

Usage:
    python3 tools/status/status.py            # human-readable answers to the standard status questions
    python3 tools/status/status.py --json     # machine-readable status
    python3 tools/status/status.py --write    # refresh the generated status section of IMPLEMENTATION-ROADMAP.md
    python3 tools/status/status.py --check    # exit 1 if that section is stale

Only --write modifies a file. All other modes are read-only.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from usestools import render, repo  # noqa: E402


def build(state: dict, catalog: dict, compat: dict) -> dict:
    canon = [s for s in catalog["skills"] if s["status"] == "canonical"]
    results_dir = repo.EVALS / "results"
    results = [repo.load_json(p) for p in sorted(results_dir.glob("*.json"))] if results_dir.is_dir() else []
    cur = next(m for m in state["milestones"] if m["id"] == state["current_milestone"])
    open_gates = {g: v["state"] for g, v in cur["gates"].items() if v["state"] not in ("PASS", "NOT_APPLICABLE")}
    unmet = [c["criterion"] for c in cur["exit_criteria"] if c["state"] not in ("PASS", "NOT_APPLICABLE")]
    task_states = Counter(t["state"] for t in state["tasks"])
    public_blockers = [b for b in state["blockers"] if any(x.startswith("release") or x.startswith("v0.9") or x.startswith("v1") for x in b["blocks"])]
    return {
        "updated": state["updated"],
        "current_milestone": state["current_milestone"],
        "current_phase": state["current_phase"],
        "completed": [f"{t['id']} {t['title']}" for t in state["tasks"] if t["state"] in ("DONE", "VERIFIED")],
        "in_progress": [f"{t['id']} {t['title']}" for t in state["tasks"] if t["state"] in ("IN_PROGRESS", "IN_REVIEW")],
        "remaining": [f"{t['id']} {t['title']} [{t['state']}]" for t in state["tasks"] if t["state"] in ("PLANNED", "READY", "BLOCKED", "FAILED")],
        "task_state_counts": dict(task_states),
        "stable_skills": [s["id"] for s in canon if repo.maturity_at_least(s["maturity"], "L3")],
        "skills_by_maturity": {m: [s["id"] for s in canon if s["maturity"] == m] for m in repo.MATURITY_ORDER[1:]},
        "evaluations_run": [f"{r['id']} ({r['type']}, {r['result']}, n={r['trials']})" for r in results],
        "verified_agents": [c["name"] for c in compat["clients"] if c["status"] == "VERIFIED"],
        "current_milestone_unmet_criteria": unmet,
        "current_milestone_open_gates": open_gates,
        "blockers": [f"{b['id']}: {b['description']}" for b in state["blockers"]],
        "public_release_ready": False if (public_blockers or not all(repo.maturity_at_least(s["maturity"], "L3") for s in canon if s["core"])) else None,
        "public_release_reason": "Public release requires all v0.9.0 gates; see blockers and stable-skill count." ,
        "next_actions": state["next_actions"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="USES project status (read-only unless --write).")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--json", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    state = repo.load_json(repo.STATE)
    catalog = repo.load_json(repo.REGISTRY / "catalog.json")
    compat = repo.load_json(repo.REGISTRY / "compatibility.json")

    if args.write or args.check:
        text = repo.ROADMAP_DOC.read_text(encoding="utf-8")
        new = repo.replace_generated(text, "status", render.render_status(state, catalog))
        if args.check:
            if new != text:
                print("IMPLEMENTATION-ROADMAP.md status section is stale; run with --write", file=sys.stderr)
                return 1
            print("IMPLEMENTATION-ROADMAP.md status section is up to date")
            return 0
        if new != text:
            repo.ROADMAP_DOC.write_text(new, encoding="utf-8")
            print(f"updated {repo.ROADMAP_DOC.relative_to(repo.ROOT)}")
        else:
            print("no changes")
        return 0

    s = build(state, catalog, compat)
    if args.json:
        print(json.dumps(s, indent=2))
        return 0

    def section(title, items):
        print(f"\n{title}")
        if not items:
            print("  (none)")
        for i in items:
            print(f"  - {i}")

    print(f"USES status — updated {s['updated']}")
    print(f"Current milestone: {s['current_milestone']} · phase: {s['current_phase']}")
    print("Task states: " + ", ".join(f"{k}={v}" for k, v in sorted(s["task_state_counts"].items())))
    section("What has been completed?", s["completed"])
    section("What is currently being developed?", s["in_progress"])
    section("What remains?", s["remaining"])
    section("Which skills are stable (L3+)?", s["stable_skills"])
    section("Skills by maturity", [f"{k}: {', '.join(v)}" for k, v in s["skills_by_maturity"].items() if v])
    section("Which evaluations have actually run?", s["evaluations_run"])
    section("Which agents have verified compatibility?", s["verified_agents"])
    section(f"What is blocking {s['current_milestone']}?",
            [f"criterion not met: {c}" for c in s["current_milestone_unmet_criteria"]] +
            [f"gate {g}: {v}" for g, v in s["current_milestone_open_gates"].items()])
    section("Recorded blockers", s["blockers"])
    print(f"\nIs the repository ready for public release? {'No' if s['public_release_ready'] is False else 'Undetermined — check release gates'}")
    print(f"  {s['public_release_reason']}")
    section("Next recommended actions", s["next_actions"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
