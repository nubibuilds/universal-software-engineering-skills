#!/usr/bin/env python3
"""Collection-level integration checks for implemented skills (read-only, deterministic, no model calls).

    python3 tools/integration/integration.py [--json] [--strict]

Reports:
  install      each skill copied alone into an empty directory still validates (standalone installation)
  references   skills named in a skill's body that are not canonical (error) or not yet implemented (info)
  boundaries   "Not for" neighbours named in a description that do not name the skill back anywhere (info)
  overlap      pairs of descriptions with high content-word overlap (candidates for responsibility review)
  context      description and body sizes, and the always-loaded cost of the whole collection
  packs        pack members exist, are implemented, and meet the pack's maturity floor

Exit status is 1 only for errors (a skill that fails standalone validation, or a reference to a
non-canonical skill); with --strict, overlap pairs above the threshold also fail.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "validator"))
from usestools import frontmatter, repo  # noqa: E402
import validate  # noqa: E402

OVERLAP_THRESHOLD = 0.35
STOP = set("""a an and or the of to for in on at by with from into as is are be it its this that when not use
used uses using skill skills such e g eg etc do does their them they which what how who whose without across
including include includes each every any all more most than then also only over under per via one two""".split())
SKILL_REF = re.compile(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`")
NOT_FOR = re.compile(r"Not for (.*)$", re.S)


def implemented(catalog: dict) -> dict:
    return {s["id"]: s for s in catalog["skills"] if s["status"] == "canonical" and s["implementation"] != "planned"}


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z-]+", text.lower()) if w not in STOP and len(w) > 2}


def check_install(sid: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / sid
        shutil.copytree(repo.SKILLS / sid, dst, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        rep = validate.Report()
        validate.validate_skill(dst, rep)
        return [f"{f.code}: {f.message}" for f in rep.findings if f.level == "error"]


HANDLES_THRESHOLD = 0.6
BUILTINS = repo.EVALS / "interoperability" / "client-builtins.json"


def responsibility_overlap(entries: dict) -> list[dict]:
    """Catalog-wide (planned skills included): two canonical skills claiming near-identical `handles` items,
    and a skill whose `handles` item also appears in its own `excludes`."""
    canonical = {sid: e for sid, e in entries.items() if e["status"] == "canonical"}
    items = [(sid, h, words(h)) for sid, e in canonical.items() for h in e["boundaries"]["handles"]]
    found = []
    for (a, ha, wa), (b, hb, wb) in combinations(items, 2):
        if a == b or not wa or not wb:
            continue
        j = len(wa & wb) / len(wa | wb)
        if j >= HANDLES_THRESHOLD:
            bounded = any(b in x for x in canonical[a]["boundaries"]["excludes"]) or any(a in x for x in canonical[b]["boundaries"]["excludes"])
            found.append({"kind": "shared-handle", "pair": sorted([a, b]), "items": [ha, hb], "jaccard": round(j, 2), "bounded_by_excludes": bounded})
    for sid, e in canonical.items():
        for h in e["boundaries"]["handles"]:
            if any(words(h) and words(h) <= words(x) for x in e["boundaries"]["excludes"]):
                found.append({"kind": "self-contradiction", "pair": [sid, sid], "items": [h], "jaccard": 1.0, "bounded_by_excludes": False})
    return sorted(found, key=lambda x: (x["bounded_by_excludes"], -x["jaccard"]))


def client_collisions(skills: list[str]) -> list[dict]:
    """USES skill names that equal, or share a stem with, a skill or command a client bundles (observed list)."""
    if not BUILTINS.is_file():
        return []
    out = []
    for c in repo.load_json(BUILTINS)["clients"]:
        names = set(c["skills"]) | set(c.get("environment_skills", [])) | set(c.get("commands", []))
        for sid in skills:
            for n in sorted(names):
                if n == sid:
                    out.append({"client": c["client"], "skill": sid, "builtin": n, "kind": "same-name", "rule": c["collision_rule"]})
                elif "-" not in n and len(n) >= 4 and sid.split("-")[0].startswith(n):
                    out.append({"client": c["client"], "skill": sid, "builtin": n, "kind": "shared-stem", "rule": c["collision_rule"]})
    return out


def analyse() -> dict:
    catalog = repo.load_json(repo.REGISTRY / "catalog.json")
    packs = repo.load_json(repo.REGISTRY / "packs.json")["packs"]
    entries = {s["id"]: s for s in catalog["skills"]}
    impl = implemented(catalog)
    out = {"skills": sorted(impl), "install": {}, "references": {}, "boundaries": [], "overlap": [], "context": {}, "packs": []}
    descs, bodies = {}, {}
    for sid in sorted(impl):
        fm = frontmatter.parse((repo.SKILLS / sid / "SKILL.md").read_text(encoding="utf-8"))
        descs[sid], bodies[sid] = fm.fields["description"], fm.body
        out["install"][sid] = check_install(sid)
        named = set(SKILL_REF.findall(fm.body)) | set(re.findall(r"\(([a-z0-9]+(?:-[a-z0-9]+)+)\)", fm.fields["description"]))
        named.discard(sid)
        refs = {"non_canonical": [], "not_implemented": []}
        for n in sorted(named):
            e = entries.get(n)
            if e is None:
                continue  # backticked text that is not a skill id (e.g. a command); not a reference
            if e["status"] in ("merged", "deprecated"):
                refs["non_canonical"].append(f"{n} ({e['status']})")
            elif e["status"] == "workflow":
                refs.setdefault("workflows", []).append(n)
            elif n not in impl:
                refs["not_implemented"].append(n)
        out["references"][sid] = refs
        refs_dir = repo.SKILLS / sid / "references"
        ref_chars = sum(p.stat().st_size for p in refs_dir.glob("*.md")) if refs_dir.is_dir() else 0
        out["context"][sid] = {"description_chars": len(fm.fields["description"]), "body_chars": len(fm.body),
                               "body_tokens_est": len(fm.body) // 4, "reference_chars": ref_chars}
    for sid, d in descs.items():
        m = NOT_FOR.search(d)
        if not m:
            continue
        for n in set(re.findall(r"\(([a-z0-9]+(?:-[a-z0-9]+)+)\)", m.group(1))):
            if n in impl and sid not in descs[n] and sid not in bodies[n] and not any(sid in x for x in entries[n]["boundaries"]["excludes"]):
                out["boundaries"].append({"skill": sid, "excludes": n, "note": f"{n} never names {sid}"})
    w = {sid: words(d.split("Not for")[0]) for sid, d in descs.items()}
    for a, b in combinations(sorted(descs), 2):
        j = len(w[a] & w[b]) / max(1, len(w[a] | w[b]))
        if j >= OVERLAP_THRESHOLD * 0.6:
            out["overlap"].append({"pair": [a, b], "jaccard": round(j, 3), "shared": sorted(w[a] & w[b]),
                                   "mutually_bounded": (b in descs[a] or b in bodies[a]) and (a in descs[b] or a in bodies[b])})
    out["overlap"].sort(key=lambda x: -x["jaccard"])
    total_desc = sum(c["description_chars"] for c in out["context"].values())
    out["context_total"] = {"skills": len(descs), "description_chars": total_desc, "description_tokens_est": total_desc // 4,
                            "max_body_tokens_est": max((c["body_tokens_est"] for c in out["context"].values()), default=0)}
    out["responsibility_overlap"] = responsibility_overlap(entries)
    out["client_collisions"] = client_collisions(sorted(impl))
    for p in packs:
        problems = []
        for sid in p["skills"]:
            s = entries.get(sid)
            if s is None or s["status"] != "canonical" or s["implementation"] == "planned":
                problems.append(f"{sid}: not an implemented canonical skill")
            elif not repo.maturity_at_least(s["maturity"], p["maturity_floor"]):
                problems.append(f"{sid}: {s['maturity']} below floor {p['maturity_floor']}")
        out["packs"].append({"pack": p["id"], "skills": len(p["skills"]), "problems": problems})
    out["workflows"] = workflow_refs(entries, impl)
    return out


def workflow_refs(entries: dict, impl: set, root: Path | None = None) -> list[dict]:
    """Every skill id a workflow names must be canonical, and implemented unless the text says '(planned)' after it."""
    out = []
    for f in sorted(((root or repo.ROOT) / "workflows").glob("*.md")):
        if f.name == "README.md":
            continue
        text = f.read_text(encoding="utf-8")
        problems, named = [], set()
        for m in re.finditer(r"`([a-z0-9]+(?:-[a-z0-9]+)+)`( \(planned\))?", text):
            sid, planned = m.group(1), bool(m.group(2))
            e = entries.get(sid)
            if e is None:
                continue  # backticked text that is not a skill id
            named.add(sid)
            if e["status"] != "canonical":
                problems.append(f"{sid}: {e['status']}, not a canonical skill")
            elif sid not in impl and not planned:
                problems.append(f"{sid}: not implemented; mark it '(planned)'")
            elif sid in impl and planned:
                problems.append(f"{sid}: implemented but marked '(planned)'")
        out.append({"workflow": f.stem, "skills": sorted(named), "problems": sorted(set(problems))})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="fail on description overlap above the threshold")
    args = ap.parse_args(argv)
    r = analyse()
    errors = sum(len(v) for v in r["install"].values()) + sum(len(v["non_canonical"]) for v in r["references"].values())
    errors += sum(len(p["problems"]) for p in r["packs"])
    errors += sum(len(w["problems"]) for w in r["workflows"])
    high = [o for o in r["overlap"] if o["jaccard"] >= OVERLAP_THRESHOLD]
    if args.strict:
        errors += len(high)
    if args.json:
        print(json.dumps(r, indent=1))
    else:
        print(f"Implemented skills: {len(r['skills'])}")
        bad = {k: v for k, v in r["install"].items() if v}
        print(f"Standalone install: {len(r['skills']) - len(bad)}/{len(r['skills'])} validate alone" + (f" — failures: {bad}" if bad else ""))
        nc = {k: v["non_canonical"] for k, v in r["references"].items() if v["non_canonical"]}
        ni = sorted({n for v in r["references"].values() for n in v["not_implemented"]})
        print(f"References: {len(nc)} skills reference non-canonical ids {nc if nc else ''}; {len(ni)} referenced skills not yet implemented: {', '.join(ni)}")
        print(f"Boundary asymmetries (informational): {len(r['boundaries'])}")
        for b in r["boundaries"]:
            print(f"  {b['skill']} excludes {b['excludes']}, but {b['note']}")
        print(f"Description overlap pairs (Jaccard >= {OVERLAP_THRESHOLD * 0.6:.2f} shown; review threshold {OVERLAP_THRESHOLD}):")
        for o in r["overlap"]:
            print(f"  {o['pair'][0]} / {o['pair'][1]}: {o['jaccard']} mutually bounded={o['mutually_bounded']} shared={o['shared']}")
        ro = r["responsibility_overlap"]
        print(f"Responsibility overlap across the catalog (handles Jaccard >= {HANDLES_THRESHOLD}): {len(ro)} "
              f"({sum(not x['bounded_by_excludes'] for x in ro)} not bounded by an excludes entry)")
        for x in ro:
            if not x["bounded_by_excludes"]:
                print(f"  {x['kind']}: {' / '.join(x['pair'])}: {x['items']} ({x['jaccard']})")
        print(f"Client name collisions (informational): {len(r['client_collisions'])}")
        for x in r["client_collisions"]:
            print(f"  {x['client']}: {x['skill']} vs bundled '{x['builtin']}' ({x['kind']})")
        c = r["context_total"]
        print(f"Context: {c['skills']} descriptions = {c['description_chars']} chars (~{c['description_tokens_est']} tokens always loaded); largest body ~{c['max_body_tokens_est']} tokens")
        for p in r["packs"]:
            print(f"Pack {p['pack']}: {p['skills']} skills, problems: {p['problems'] or 'none'}")
        for w in r["workflows"]:
            print(f"Workflow {w['workflow']}: {len(w['skills'])} skills named, problems: {w['problems'] or 'none'}")
        print(f"\n{errors} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
