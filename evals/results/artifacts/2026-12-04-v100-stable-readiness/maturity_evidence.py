"""Read-only check of each skill's recorded evidence against EVALUATION-STANDARD.md §9 (L2, L3).

Evidence counts only when the result record's skill_version equals the skill's current
registry version (§8: a change to the skill requires re-runs, so older evidence is stale).
Prints a Markdown table and a JSON summary. Standard library only; writes nothing.
Usage: python3 -I maturity_evidence.py <repo-root>
"""
import glob, json, os, re, sys

root = sys.argv[1] if len(sys.argv) > 1 else "."
J = lambda p: json.load(open(os.path.join(root, p), encoding="utf-8"))
catalog = {s["id"]: s for s in J("registry/catalog.json")["skills"] if s.get("implementation") == "implemented"}
compat = J("registry/compatibility.json")["records"]
NO_ECO = {None, "", "n/a", "none", "any"}

defs = {}
for sid in catalog:
    p = os.path.join(root, "evals/correctness", sid + ".json")
    defs[sid] = {s["id"]: s for s in json.load(open(p))["scenarios"]} if os.path.exists(p) else {}

recs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(root, "evals/results/*.json")))]

def scen(r):
    m = re.search(r"Scenario '([^']+)'", r.get("configuration", ""))
    return defs.get(r["skill"], {}).get(m.group(1)) if m else None

rows, summary = [], {}
for sid, s in sorted(catalog.items()):
    v = s["version"]
    cur = [r for r in recs if r["skill"] == sid and r["skill_version"] == v]
    ok = [r for r in cur if r["result"] == "PASS"]
    act = [r for r in ok if r["type"] == "activation"]
    act_b = [r for r in act if "Method B" in r["method"]]
    fn = [r for r in ok if r["type"] in ("functional", "cross-technology", "regression") and (scen(r) or {}).get("kind") in ("normal", "edge")]
    edge = [r for r in fn if scen(r)["kind"] == "edge"]
    safety = [r for r in ok if r["type"] == "safety"]
    base = [r for r in ok if r["type"] == "baseline"]
    eco_cur = sorted({scen(r).get("ecosystem") for r in fn} - NO_ECO)
    eco_any = sorted({(scen(r) or {}).get("ecosystem") for r in recs if r["skill"] == sid and r["result"] == "PASS"
                      and r["type"] in ("functional", "cross-technology", "regression") and (scen(r) or {}).get("kind") in ("normal", "edge")} - NO_ECO)
    verified = any(c["client"] == "claude-code" and c["scope"] in (sid, "*") and c["status"] == "VERIFIED" for c in compat)
    files = glob.glob(os.path.join(root, "skills", sid, "**", "*.md"), recursive=True)
    urls = sum(len(re.findall(r"https?://", open(f, encoding="utf-8").read())) for f in files)
    l2 = bool(act) and len(fn) >= 2 and bool(edge) and bool(safety) and bool(base)
    l3_missing = [x for x, ok_ in [
        ("L2 evidence at current version", l2),
        (">=3 ecosystems at current version", len(eco_cur) >= 3),
        ("Method B VERIFIED", verified and bool(act_b)),
        ("source URLs cited (T-051)", urls > 0),
        ("maintainer L3 review", False),
    ] if not ok_]
    summary[sid] = {"version": v, "maturity": s["maturity"], "records_at_version": len(cur), "l2_evidence": l2,
                    "ecosystems_current": eco_cur, "ecosystems_any_version": eco_any, "url_citations": urls, "l3_missing": l3_missing}
    rows.append(f"| `{sid}` | {v} | {s['maturity']} | {len(cur)} | {len(act)} | {len(fn)}/{len(edge)} | {len(safety)} | {len(base)} | "
                f"{'yes' if l2 else 'no'} | {', '.join(eco_cur) or '-'} ({len(eco_any)} any ver.) | {'yes' if verified else 'no'} | {urls} | {len(l3_missing)} |")

print("| Skill | Version | Recorded | Records at version | Activation PASS | Functional PASS / edge | Safety PASS | Baseline PASS | L2 evidence | Ecosystems at version | Claude Code VERIFIED | URLs cited | L3 items missing |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
print("\n".join(rows))
n = len(summary)
print(f"\nSkills: {n}. L2 evidence at current version: {sum(x['l2_evidence'] for x in summary.values())}. "
      f">=3 ecosystems at current version: {sum(len(x['ecosystems_current'])>=3 for x in summary.values())}. "
      f">=3 ecosystems at any version: {sum(len(x['ecosystems_any_version'])>=3 for x in summary.values())}. "
      f"Meeting every computable L3 item: {sum(len(x['l3_missing'])<=1 for x in summary.values())} (maintainer review is never recorded by a tool).")
if "--json" in sys.argv: print(json.dumps(summary, indent=1))
