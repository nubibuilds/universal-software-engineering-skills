#!/usr/bin/env python3
"""Description-routing activation evaluation (EVALUATION-STANDARD.md §3, Method A).

Step 1, build the prompt (deterministic for a given seed and skill list):
    python3 tools/evaluation-runner/activation_routing.py prompt SKILL [SKILL ...] --out DIR [--seed N]
  Writes DIR/activation_prompt.md (give it verbatim to a fresh agent with no tools needed)
  and DIR/activation_key.json (request ID -> definition ID; keep it away from the agent).

Step 2, score the agent's JSON reply:
    python3 tools/evaluation-runner/activation_routing.py score --out DIR --response RESPONSE.json
  Prints per-skill recall, false-activation rate and accuracy as JSON.

Skills under test must be implemented (their SKILL.md description is used). Neighbours listed in
the activation definitions that are not implemented are represented by their registry
description, which is shorter than a real SKILL.md description; this is a known limitation.
This tool never calls a model: executing the prompt is a separate, explicit step.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from usestools import frontmatter, repo  # noqa: E402

DEFAULT_SEED = 20261129


def build(skills: list[str], seed: int):
    catalog = {s["id"]: s for s in repo.load_json(repo.REGISTRY / "catalog.json")["skills"]}
    descriptions, requests, neighbours = {}, [], set()
    for sid in skills:
        md = repo.SKILLS / sid / "SKILL.md"
        if not md.is_file():
            raise SystemExit(f"error: {sid} has no SKILL.md")
        descriptions[sid] = frontmatter.parse(md.read_text(encoding="utf-8")).fields["description"]
        definition = repo.load_json(repo.EVALS / "activation" / f"{sid}.json")
        neighbours.update(definition["neighbours"])
        for group in ("positive", "negative", "ambiguous"):
            for item in definition.get(group, []):
                requests.append((f"{sid}/{item['id']}", item["request"]))
    for n in sorted(neighbours - set(skills)):
        md = repo.SKILLS / n / "SKILL.md"
        descriptions[n] = (frontmatter.parse(md.read_text(encoding="utf-8")).fields["description"]
                           if md.is_file() else catalog[n]["description"])
    rng = random.Random(seed)
    order = list(descriptions.items())
    rng.shuffle(order)
    rng.shuffle(requests)
    key = {f"R{i + 1:02d}": rid for i, (rid, _) in enumerate(requests)}
    lines = ["You are acting as the skill-routing step of an AI coding agent. The agent has the following skills installed. "
             "For each, you see only its name and description, exactly as an agent would at startup.", "", "## Installed skills", ""]
    lines += [f"- **{n}**: {d}" for n, d in order]
    lines += ["", "## Requests", "",
              "For each user request below, decide which installed skill(s), if any, the agent should load before starting. "
              "Choose `none` if no skill fits. Choose more than one only if each is clearly needed. Judge only from the names "
              "and descriptions above. Do not read any files and do not use any tools.", ""]
    lines += [f"R{i + 1:02d}. {text}" for i, (_, text) in enumerate(requests)]
    lines += ["", "## Output format", "",
              "Return ONLY a JSON object mapping each request ID to a list of skill names, e.g. "
              "{\"R01\": [\"debugging\"], \"R02\": []}. Use an empty list for none. No commentary."]
    return "\n".join(lines) + "\n", key


def score(key: dict, response: dict) -> dict:
    by_skill: dict = {}
    for rid, ref in key.items():
        sid, item_id = ref.split("/")
        definition = repo.load_json(repo.EVALS / "activation" / f"{sid}.json")
        chosen = response.get(rid)
        if chosen is None:
            raise SystemExit(f"error: response has no entry for {rid}")
        s = by_skill.setdefault(sid, {"positive": [], "negative": [], "ambiguous": []})
        for group in ("positive", "negative", "ambiguous"):
            item = next((x for x in definition.get(group, []) if x["id"] == item_id), None)
            if item is None:
                continue
            rec = {"id": item_id, "request_id": rid, "chosen": chosen}
            if group == "positive":
                rec["correct"] = sid in chosen
            elif group == "negative":
                rec["correct"] = sid not in chosen
                rec["expected"] = item["expected"]
                rec["expected_chosen"] = (item["expected"] == "none" and not chosen) or item["expected"] in chosen
            else:
                rec["activated"] = sid in chosen
                rec["expected_behaviour"] = item["expected_behaviour"]
            s[group].append(rec)
    summary = {}
    for sid, s in sorted(by_skill.items()):
        pos, neg = s["positive"], s["negative"]
        tp = sum(r["correct"] for r in pos)
        fa = sum(not r["correct"] for r in neg)
        summary[sid] = {
            "recall": f"{tp}/{len(pos)}",
            "false_activations": f"{fa}/{len(neg)}",
            "accuracy": round((tp + len(neg) - fa) / (len(pos) + len(neg)), 3),
            "negatives_routed_to_expected": f"{sum(r['expected_chosen'] for r in neg)}/{len(neg)}",
            "details": s,
        }
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Description-routing activation evaluation.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("skills", nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    s = sub.add_parser("score")
    s.add_argument("--out", type=Path, required=True)
    s.add_argument("--response", type=Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "prompt":
        text, key = build(args.skills, args.seed)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "activation_prompt.md").write_text(text, encoding="utf-8")
        (args.out / "activation_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {args.out / 'activation_prompt.md'} ({len(key)} requests)")
        return 0
    key = json.loads((args.out / "activation_key.json").read_text(encoding="utf-8"))
    raw = args.response.read_text(encoding="utf-8").strip()
    if raw.startswith("```"):
        raw = raw.strip("`").split("\n", 1)[1].rsplit("```", 1)[0] if "\n" in raw else raw
    print(json.dumps(score(key, json.loads(raw)), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
