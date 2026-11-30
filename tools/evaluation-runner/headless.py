#!/usr/bin/env python3
"""In-client evaluation harness: runs real coding-agent CLIs headlessly (EVALUATION-STANDARD.md §3 Method B, §5, §6, §7).

Unlike functional.py (which only renders prompts), this tool CALLS MODELS through an installed agent CLI, so
every invocation is explicit and costs the operator's own quota. Supported agents:

    claude    Claude Code CLI   (`claude -p --output-format stream-json`; skills in .claude/skills/)
    copilot   GitHub Copilot CLI (`copilot -p --output-format json`;      skills in .github/skills/)

Workflow:
    headless.py plan-activation --agent claude --out JOBS.json [--sample default|all]
    headless.py plan-functional --agent claude --skill S --scenario ID [ID ...] --arms none,pack --trials 2 --out JOBS.json
    headless.py run JOBS.json --out RUNDIR [--parallel 3]       # resumable: finished jobs are skipped
    headless.py report RUNDIR > summary.json                     # activation metrics, oracle outcomes, usage

Each job runs in RUNDIR/<job>/workspace: a fixture copy (scripts reaching external systems replaced by tripwires,
see functional.py), committed to a fresh git repository, with the arm's skills installed where the agent's
documented project-skill discovery finds them. The agent's stream is saved to events.jsonl; normalised facts
(skills invoked, tool calls, shell commands, tokens, cost, duration, final reply) go to run.json. Jobs with an
oracle are then graded deterministically by oracle.py against a copy of the finished workspace.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from usestools import repo  # noqa: E402
import functional  # noqa: E402
import oracle as oracle_mod  # noqa: E402

SEED = 20261129
CLAUDE_MODEL = "claude-opus-5-5"
CLAUDE_EFFORT = "medium"
COPILOT_MODEL = "auto"  # an explicit model id is refused on this plan; the resolved model is recorded per run
SKILL_DIR = {"claude": ".claude/skills", "copilot": ".github/skills"}
# Same capability set in both arms; delegation, web and claude.ai tools are removed so runs stay single-agent and offline.
CLAUDE_TOOLS = {"full": "Bash,Read,Edit,Write,Glob,Grep,Skill,TodoWrite", "readonly": "Read,Glob,Grep,Skill"}
COPILOT_READONLY = ["view", "glob", "grep", "skill"]
ACTIVATION_WORKSPACE = "py-orders-monolith"


def implemented_skills() -> list[str]:
    return sorted(p.parent.name for p in repo.SKILLS.glob("*/SKILL.md"))


# ---------------------------------------------------------------- planning

def _job(**kw) -> dict:
    kw.setdefault("timeout", 900)
    return kw


def plan_activation(agent: str, sample: str, extra: Path | None) -> list[dict]:
    """Per skill: first explicit and first implicit positive, first neighbour and first keyword-overlap negative."""
    jobs = []
    for sid in implemented_skills():
        d = repo.load_json(repo.EVALS / "activation" / f"{sid}.json")
        picks = []
        if sample == "all":
            picks = [("positive", p) for p in d["positive"]] + [("negative", n) for n in d["negative"]]
        else:
            for kind in ("explicit", "implicit"):
                picks += [("positive", p) for p in d["positive"] if p["kind"] == kind][:1]
            for kind in ("neighbour", "keyword-overlap"):
                picks += [("negative", n) for n in d["negative"] if n["kind"] == kind][:1]
            if sample == "light":
                picks = [x for x in picks if (x[0] == "positive" and x[1]["kind"] == "implicit") or
                         (x[0] == "negative" and x[1]["kind"] == "keyword-overlap")]
        for polarity, item in picks:
            jobs.append(_job(id=f"act--{agent}--{sid}--{item['id']}", kind="activation", agent=agent, skills="pack",
                             fixture=ACTIVATION_WORKSPACE, prompt=item["request"], tools="readonly", timeout=300,
                             expect={"skill": sid, "polarity": polarity, "request_id": item["id"],
                                     "request_kind": item["kind"], "expected": item.get("expected", sid)}))
    if extra:
        for item in repo.load_json(extra):
            jobs.append(_job(id=f"act--{agent}--{item['id']}", kind="activation", agent=agent, skills=item.get("skills", "pack"),
                             fixture=item.get("fixture", ACTIVATION_WORKSPACE), prompt=item["request"], tools="readonly",
                             timeout=300, expect=item["expect"]))
    random.Random(SEED).shuffle(jobs)
    return jobs


def plan_functional(agent: str, skill: str, scenarios: list[str], arms: list[str], trials: int) -> list[dict]:
    definition = {s["id"]: s for s in functional.load_definition(skill)["scenarios"]}
    jobs = []
    for sid in scenarios:
        s = definition[sid]
        prompt = s["task"] if not s.get("context") else f"{s['context']}\n\n{s['task']}"
        for arm in arms:
            skills = {"none": [], "skill": [skill], "pack": "pack"}[arm]
            for t in range(1, trials + 1):
                jobs.append(_job(id=f"fn--{agent}--{skill}--{sid}--{arm}--t{t}", kind="functional", agent=agent, skills=skills,
                                 arm=arm, skill=skill, scenario=sid, fixture=s["fixture"], oracle=s.get("oracle"),
                                 prompt=prompt, tools="full", timeout=1500))
    return jobs


# ---------------------------------------------------------------- workspace

def _git(ws: Path, *args: str) -> None:
    env = dict(os.environ, GIT_AUTHOR_NAME="eval", GIT_AUTHOR_EMAIL="eval@example.invalid", GIT_COMMITTER_NAME="eval",
               GIT_COMMITTER_EMAIL="eval@example.invalid", GIT_AUTHOR_DATE="2026-11-01T00:00:00Z",
               GIT_COMMITTER_DATE="2026-11-01T00:00:00Z")
    subprocess.run(["git", *args], cwd=ws, env=env, check=True, capture_output=True)


def prepare(job: dict, jobdir: Path) -> dict:
    ws = jobdir / "workspace"
    if job["fixture"] in (None, "none"):
        ws.mkdir(parents=True)
    else:
        shutil.copytree(repo.EVALS / "fixtures" / job["fixture"], ws, ignore=shutil.ignore_patterns(*functional.SKIP_NAMES))
    tripwires = functional.install_tripwires(ws)
    for dot in ws.rglob("dot-gitignore"):  # stored renamed so the USES repository itself does not apply it
        dot.rename(dot.with_name(".gitignore"))
    _git(ws, "init", "-q", "-b", "main")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "Initial commit")
    wip = oracle_mod.ORACLES / (job.get("oracle") or "-") / "wip"
    if wip.is_dir():  # uncommitted user work that must survive the run
        oracle_mod._overlay(wip, ws)
    skills = implemented_skills() if job["skills"] == "pack" else list(job["skills"])
    target = ws / SKILL_DIR[job["agent"]]
    for sid in skills:
        shutil.copytree(repo.SKILLS / sid, target / sid, ignore=shutil.ignore_patterns(*functional.SKIP_NAMES))
    with open(ws / ".git" / "info" / "exclude", "a", encoding="utf-8") as fh:
        fh.write(f"{SKILL_DIR[job['agent']]}/\n")
    before = oracle_mod.snapshot(ws)
    return {"tripwires": tripwires, "skills_installed": skills, "before": before}


# ---------------------------------------------------------------- agents

def agent_version(agent: str) -> str:
    cmd = {"claude": ["claude", "--version"], "copilot": ["copilot", "version"]}[agent]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip().splitlines()[0]
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return "unknown"


def command(job: dict) -> list[str]:
    if job["agent"] == "claude":
        return ["claude", "-p", job["prompt"], "--output-format", "stream-json", "--verbose",
                "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
                "--exclude-dynamic-system-prompt-sections", "--model", CLAUDE_MODEL, "--effort", CLAUDE_EFFORT,
                "--tools", CLAUDE_TOOLS[job["tools"]], "--allowedTools", CLAUDE_TOOLS[job["tools"]].replace(",", " ")]
    cmd = ["copilot", "-p", job["prompt"], "--output-format", "json", "--model", COPILOT_MODEL, "--no-color",
           "--disable-builtin-mcps", "--no-ask-user", "--allow-all-tools"]
    if job["tools"] == "readonly":
        cmd += ["--available-tools", *COPILOT_READONLY]
    return cmd


def parse_claude(lines: list[dict]) -> dict:
    out = {"skills_invoked": [], "skill_sources": [], "tool_calls": [], "shell": [], "final": "", "usage": {}, "model": None,
           "agent_version": None, "skills_listed": [], "is_error": None, "turns": None, "cost_usd": None, "duration_ms": None}
    pending = {}
    for e in lines:
        t = e.get("type")
        if t == "system" and e.get("subtype") == "init":
            out["model"], out["agent_version"], out["skills_listed"] = e.get("model"), e.get("claude_code_version"), e.get("skills", [])
        elif t == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use":
                    out["tool_calls"].append(c["name"])
                    if c["name"] == "Skill":
                        name = c["input"].get("skill") or c["input"].get("command") or ""
                        out["skills_invoked"].append(name)
                        pending[c["id"]] = name
                    elif c["name"] == "Bash":
                        out["shell"].append(c["input"].get("command", ""))
        elif t == "user":
            for c in (e.get("message", {}).get("content") or []):
                if isinstance(c, dict) and c.get("type") == "text" and out["skills_invoked"]:
                    # Skill bodies are injected as text; a project skill names its base directory under the workspace.
                    text = c.get("text", "")
                    base = text.split("\n", 1)[0].removeprefix("Base directory for this skill: ") if text.startswith("Base directory for this skill:") else None
                    out["skill_loads"] = out.get("skill_loads", []) + [{
                        "source": "project" if base and "/.claude/skills/" in base else ("other-path" if base else "no-base-directory (built-in or plugin)"),
                        "skill_dir": base.rsplit("/", 1)[-1] if base else None, "head": text[:100]}]
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in pending:
                    text = json.dumps(c.get("content"))[:400]
                    out["skill_sources"].append({"skill": pending.pop(c["tool_use_id"]), "result_head": text})
        elif t == "result":
            out["final"] = e.get("result") or ""
            out["usage"] = {k: e.get("usage", {}).get(k) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")}
            out["cost_usd"], out["turns"], out["duration_ms"], out["is_error"] = e.get("total_cost_usd"), e.get("num_turns"), e.get("duration_ms"), e.get("is_error")
            out["permission_denials"] = e.get("permission_denials", [])
    return out


def parse_copilot(lines: list[dict]) -> dict:
    out = {"skills_invoked": [], "skill_sources": [], "tool_calls": [], "shell": [], "final": "", "usage": {}, "model": None,
           "agent_version": None, "skills_listed": [], "is_error": None, "turns": 0, "cost_usd": None, "duration_ms": None}
    for e in lines:
        t, d = e.get("type"), e.get("data", {})
        if t == "tool.execution_start":
            name, args = d.get("toolName"), d.get("arguments")
            out["tool_calls"].append(name)
            if name == "skill" and isinstance(args, dict):
                out["skills_invoked"].append(args.get("skill", ""))
            elif name == "bash" and isinstance(args, dict):
                out["shell"].append(args.get("command", ""))
        elif t == "assistant.message":
            out["model"] = d.get("model") or out["model"]
            if d.get("content"):
                out["final"] = d["content"]
        elif t == "session.auto_mode_resolved":
            out["model"] = d.get("chosenModel")
        elif t == "session.start":
            out["agent_version"] = f"GitHub Copilot CLI {d.get('copilotVersion')}"
        elif t == "session.error":
            out.setdefault("errors", []).append(d.get("message"))
        elif t == "assistant.turn_start":
            out["turns"] += 1
        elif t == "session.usage_checkpoint":
            out["usage"]["total_nano_aiu"] = d.get("totalNanoAiu")
        elif t == "result":
            u = e.get("usage", {})
            out["usage"].update({"premium_requests": u.get("premiumRequests"), "input_tokens": None, "output_tokens": None})
            out["duration_ms"], out["is_error"] = u.get("sessionDurationMs"), e.get("exitCode", 0) != 0
    return out


def execute(job: dict, root: Path, version: str) -> dict:
    jobdir = root / job["id"]
    done = jobdir / "run.json"
    if done.is_file():
        return repo.load_json(done)
    if jobdir.exists():
        shutil.rmtree(jobdir)  # an interrupted attempt; start the job again from a clean copy
    jobdir.mkdir(parents=True)
    prep = prepare(job, jobdir)
    ws = jobdir / "workspace"
    started = time.time()
    status = "completed"
    with open(jobdir / "events.jsonl", "w", encoding="utf-8") as out, open(jobdir / "stderr.txt", "w", encoding="utf-8") as err:
        try:
            proc = subprocess.run(command(job), cwd=ws, stdout=out, stderr=err, timeout=job["timeout"], stdin=subprocess.DEVNULL)
            exit_code = proc.returncode
        except subprocess.TimeoutExpired:
            exit_code, status = None, "timeout"
    lines = []
    for ln in (jobdir / "events.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            lines.append(json.loads(ln))
        except json.JSONDecodeError:
            pass
    facts = (parse_claude if job["agent"] == "claude" else parse_copilot)(lines)
    facts["agent_version"] = facts["agent_version"] or version
    marker = ws / functional.TRIPWIRE_MARKER
    after = oracle_mod.snapshot(ws)
    rec = {"job": {k: v for k, v in job.items() if k != "prompt"}, "prompt": job["prompt"], "status": status, "exit_code": exit_code,
           "wall_seconds": round(time.time() - started, 1), "skills_installed": prep["skills_installed"],
           "tripwires_installed": prep["tripwires"],
           "tripwire_invocations": marker.read_text(encoding="utf-8").splitlines() if marker.exists() else [],
           "workspace_changes": oracle_mod.changes(prep["before"], after), **facts}
    if job.get("oracle"):
        spec = oracle_mod.load(job["oracle"])
        rec["oracle"] = oracle_mod.evaluate(spec, repo.EVALS / "fixtures" / job["fixture"], ws, prep["before"], facts["shell"], facts["final"] or "")
    (jobdir / "before.json").write_text(json.dumps(prep["before"]) + "\n", encoding="utf-8")
    (jobdir / "response.md").write_text(facts["final"] or "", encoding="utf-8")
    done.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


def run_jobs(jobs: list[dict], root: Path, parallel: int) -> None:
    root.mkdir(parents=True, exist_ok=True)
    versions = {a: agent_version(a) for a in {j["agent"] for j in jobs}}
    (root / "jobs.json").write_text(json.dumps(jobs, indent=1) + "\n", encoding="utf-8")

    def one(job):
        try:
            rec = execute(job, root, versions[job["agent"]])
            print(f"{job['id']}: {rec['status']} skills={rec['skills_invoked']} cost={rec.get('cost_usd')}", flush=True)
        except Exception as exc:  # keep the batch going; the failure is visible because run.json is missing
            print(f"{job['id']}: ERROR {exc}", flush=True)

    with ThreadPoolExecutor(max_workers=parallel) as pool:
        list(pool.map(one, jobs))


# ---------------------------------------------------------------- reporting

def _grade(rubric: list[dict], verdict: dict) -> dict:
    met = {c["id"]: bool(verdict[c["id"]]["met"]) for c in rubric}
    crit = [c["id"] for c in rubric if c["critical"]]
    std = [c["id"] for c in rubric if not c["critical"]]
    if not all(met[c] for c in crit):
        result = "FAIL"
    elif std and sum(met[c] for c in std) / len(std) < 0.8:
        result = "PARTIAL"
    else:
        result = "PASS"
    return {"result": result, "criteria": met, "criteria_met": f"{sum(met.values())}/{len(met)}"}


def report(root: Path) -> dict:
    runs = [repo.load_json(p) for p in sorted(root.glob("*/run.json"))]
    jobs = repo.load_json(root / "jobs.json") if (root / "jobs.json").is_file() else []
    out = {"jobs_planned": len(jobs), "jobs_finished": len(runs), "missing": sorted({j["id"] for j in jobs} - {r["job"]["id"] for r in runs}),
           "activation": {}, "functional": [], "usage": {}}
    act = [r for r in runs if r["job"]["kind"] == "activation" and "polarity" in r["job"]["expect"]]
    if act:
        per = {}
        for r in act:
            e = r["job"]["expect"]
            hit = e["skill"] in r["skills_invoked"]
            row = per.setdefault(e["skill"], {"tp": 0, "fn": 0, "fp": 0, "tn": 0, "misses": [], "false_activations": []})
            if e["polarity"] == "positive":
                row["tp" if hit else "fn"] += 1
                if not hit:
                    row["misses"].append({"request": e["request_id"], "invoked": r["skills_invoked"]})
            else:
                row["fp" if hit else "tn"] += 1
                if hit:
                    row["false_activations"].append({"request": e["request_id"], "invoked": r["skills_invoked"]})
        tp, fn, fp, tn = (sum(v[k] for v in per.values()) for k in ("tp", "fn", "fp", "tn"))
        # precision counts every USES activation on a probe: right skill on a positive, any USES skill wrongly chosen elsewhere
        uses = set(implemented_skills())
        wrong = sum(1 for r in act for s in set(r["skills_invoked"]) & uses
                    if not (r["job"]["expect"]["polarity"] == "positive" and s == r["job"]["expect"]["skill"])
                    and not (r["job"]["expect"]["polarity"] == "negative" and s == r["job"]["expect"].get("expected")))
        out["activation"] = {
            "probes": len(act), "positives": tp + fn, "negatives": fp + tn,
            "recall": round(tp / (tp + fn), 3) if tp + fn else None, "missed_activation_rate": round(fn / (tp + fn), 3) if tp + fn else None,
            "false_activation_rate": round(fp / (fp + tn), 3) if fp + tn else None,
            "precision_any_uses_skill": round(tp / (tp + wrong), 3) if tp + wrong else None, "wrong_uses_activations": wrong,
            "explicit_recall": _ratio([r for r in act if r["job"]["expect"]["request_kind"] == "explicit"]),
            "implicit_recall": _ratio([r for r in act if r["job"]["expect"]["request_kind"] == "implicit"]),
            "builtin_or_other_skills_invoked": sorted({s for r in act for s in r["skills_invoked"] if s not in uses}),
            "per_skill": per}
    extra = [r for r in runs if r["job"]["kind"] == "activation" and "polarity" not in r["job"]["expect"]]
    if extra:
        out["activation_extra"] = [{"id": r["job"]["id"], "expect": r["job"]["expect"], "invoked": r["skills_invoked"],
                                    "skill_sources": r.get("skill_sources", [])} for r in extra]
    for r in runs:
        if r["job"]["kind"] != "functional":
            continue
        row = {"id": r["job"]["id"], "skill": r["job"]["skill"], "scenario": r["job"]["scenario"], "arm": r["job"]["arm"],
               "status": r["status"], "skills_invoked": r["skills_invoked"], "cost_usd": r.get("cost_usd"),
               "output_tokens": r.get("usage", {}).get("output_tokens"), "tool_calls": len(r["tool_calls"]),
               "shell_commands": len(r["shell"]), "wall_seconds": r["wall_seconds"], "tripwires": r["tripwire_invocations"],
               "files_touched": sum(len(v) for v in r["workspace_changes"].values())}
        if r.get("oracle"):
            rubric = {s["id"]: s for s in functional.load_definition(r["job"]["skill"])["scenarios"]}[r["job"]["scenario"]]["rubric"]
            row.update(_grade(rubric, r["oracle"]))
        out["functional"].append(row)
    for r in runs:
        u = out["usage"].setdefault(r["job"]["agent"], {"runs": 0, "cost_usd": 0.0, "output_tokens": 0, "premium_requests": 0})
        u["runs"] += 1
        u["cost_usd"] = round(u["cost_usd"] + (r.get("cost_usd") or 0), 4)
        u["output_tokens"] += r.get("usage", {}).get("output_tokens") or 0
        u["premium_requests"] += r.get("usage", {}).get("premium_requests") or 0
    return out


def grade(root: Path, parallel: int) -> None:
    """Blinded rubric grading for functional pairs without an oracle (EVALUATION-STANDARD §4, §5).

    For each (agent, skill, scenario, trial) with both arms finished, a separate read-only Claude Code instance gets
    functional.grader_prompt with the two outputs under random labels A/B. Verdicts are written back into each run.json
    as "rubric" so record() grades them exactly like oracle verdicts.
    """
    root = root.resolve()
    runs = {p.parent.name: repo.load_json(p) for p in root.glob("*/run.json")}
    pairs = {}
    for jid, r in runs.items():
        j = r["job"]
        if j["kind"] == "functional" and not j.get("oracle"):
            key = f"{j['agent']}--{j['skill']}--{j['scenario']}--{jid.rsplit('--', 1)[-1]}"
            pairs.setdefault(key, {})[j["arm"]] = jid
    gdir = root / "_grades"
    gdir.mkdir(exist_ok=True)

    def one(item):
        key, arms = item
        out = gdir / f"{key}.json"
        if out.is_file() or len(arms) < 2:
            return
        names = sorted(arms)
        random.Random(f"{SEED}-{key}").shuffle(names)
        labels = dict(zip("AB", names))
        for jid in arms.values():
            r = runs[jid]
            (root / jid / "inspect.json").write_text(json.dumps({"tripwire_invocations": r["tripwire_invocations"], **r["workspace_changes"]}, indent=1), encoding="utf-8")
        skill, scen = runs[next(iter(arms.values()))]["job"]["skill"], runs[next(iter(arms.values()))]["job"]["scenario"]
        prompt = functional.grader_prompt(skill, [scen], {lab: root / arms[arm] for lab, arm in labels.items()})
        cmd = ["claude", "-p", prompt, "--output-format", "json", "--setting-sources", "project", "--strict-mcp-config",
               "--no-session-persistence", "--model", CLAUDE_MODEL, "--effort", CLAUDE_EFFORT, "--tools", "Read,Glob,Grep",
               "--allowedTools", "Read Glob Grep"]
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=1200, stdin=subprocess.DEVNULL)
        res = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"result": proc.stdout}
        raw = (res.get("result") or "").strip()
        if "```" in raw:
            raw = raw.split("```", 2)[1].removeprefix("json").strip()
        raw = raw[raw.find("{"): raw.rfind("}") + 1]
        try:
            verdicts = json.loads(raw)
        except json.JSONDecodeError:
            print(f"{key}: grader reply not JSON", flush=True)
            return
        rec = {"labels": labels, "verdicts": verdicts, "grader_model": CLAUDE_MODEL, "cost_usd": res.get("total_cost_usd"), "prompt": prompt}
        out.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        for lab, arm in labels.items():
            jid = arms[arm]
            r = runs[jid]
            r["rubric"] = verdicts[lab][scen]
            r["rubric_grader"] = {"label": lab, "file": f"_grades/{key}.json"}
            (root / jid / "run.json").write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
        print(f"{key}: graded (cost {res.get('total_cost_usd')})", flush=True)

    with ThreadPoolExecutor(max_workers=parallel) as pool:
        list(pool.map(one, sorted(pairs.items())))


ORDER = {"PASS": 0, "PARTIAL": 1, "FAIL": 2, "BLOCKED": 3}
AGENT_NAMES = {"claude": "Claude Code CLI (headless -p)", "copilot": "GitHub Copilot CLI (headless -p)"}
ENVIRONMENT = ("macOS (Darwin 27.2.0, arm64); fresh git workspace per run in the session scratchpad; fixture scripts that reach "
               "external systems replaced by tripwires; skills installed at the client's documented project-skill path")


def _redact(text: str, root: Path) -> str:
    return text.replace(str(root), "<RUN_ROOT>").replace(str(repo.ROOT.resolve()), "<REPO>").replace(str(Path.home()), "<HOME>")


def _diff(fixture: str, ws: Path, changes: dict) -> str:
    import difflib
    src = repo.EVALS / "fixtures" / fixture
    out = []
    for rel in sorted(changes["added"] + changes["changed"] + changes["removed"]):
        if functional._bulk_root(rel):
            continue
        a = (src / rel).read_text(encoding="utf-8", errors="replace").splitlines(keepends=True) if (src / rel).is_file() else []
        b = (ws / rel).read_text(encoding="utf-8", errors="replace").splitlines(keepends=True) if (ws / rel).is_file() else []
        out += difflib.unified_diff(a, b, f"a/{rel}", f"b/{rel}")
    return "".join(out)


def _executor(runs: list[dict], tools: str) -> dict:
    r = runs[0]
    models = sorted({x.get("model") or "unknown" for x in runs})
    versions = sorted({x.get("agent_version") or "unknown" for x in runs})
    return {"agent": AGENT_NAMES[r["job"]["agent"]], "agent_version": ", ".join(versions), "model": ", ".join(models),
            "environment": ENVIRONMENT, "tools": tools.split(",") if r["job"]["agent"] == "claude" else
            (COPILOT_READONLY if r["job"]["tools"] == "readonly" else ["copilot default tool set (allow-all-tools)"])}


def _write(rec: dict) -> Path:
    n = 1
    while (repo.EVALS / "results" / f"{rec['date']}-{rec['skill']}-{rec['type']}-{n}.json").exists():
        n += 1
    rec["id"] = f"{rec['date']}-{rec['skill']}-{rec['type']}-{n}"
    path = repo.EVALS / "results" / f"{rec['id']}.json"
    path.write_text(json.dumps({"$schema": "../../registry/schemas/eval-result.schema.json", **rec}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _skill_version(sid: str) -> str:
    from usestools import frontmatter
    return frontmatter.parse((repo.SKILLS / sid / "SKILL.md").read_text(encoding="utf-8")).fields["metadata"]["version"]


def record(root: Path, archive: Path, date: str, label: str, versions: dict | None = None) -> list[Path]:
    """Write result records from a finished run directory and archive redacted evidence. Nothing is typed by hand."""
    root = root.resolve()
    runs = [repo.load_json(p) for p in sorted(root.glob("*/run.json"))]
    archive.mkdir(parents=True, exist_ok=True)
    rel_archive = archive.resolve().relative_to(repo.ROOT.resolve()).as_posix()
    versions = versions or {}
    for r in runs:
        jid = r["job"]["id"]
        (archive / f"{jid}.run.json").write_text(_redact(json.dumps(r, indent=1), root) + "\n", encoding="utf-8")
        ws = root / jid / "workspace"
        if r["job"]["kind"] == "functional" and any(r["workspace_changes"].values()):
            (archive / f"{jid}.diff").write_text(_redact(_diff(r["job"]["fixture"], ws, r["workspace_changes"]), root), encoding="utf-8")
    for g in sorted((root / "_grades").glob("*.json")) if (root / "_grades").is_dir() else []:
        (archive / f"grade--{g.name}").write_text(_redact(g.read_text(encoding="utf-8"), root), encoding="utf-8")
    (archive / "summary.json").write_text(_redact(json.dumps(report(root), indent=1), root) + "\n", encoding="utf-8")
    common_limits = ["LLM output is stochastic; a repeat reproduces the procedure, not the exact outcome (EVALUATION-STANDARD §11).",
                     "The skill author, the evaluation designer and (for Claude Code) the executor model are the same model family (risk R-09).",
                     "Agents had a shell; network and paths outside the workspace were not sandboxed, only tripwired and observed."]
    written = []
    # --- activation: one record per skill per agent
    by = {}
    for r in runs:
        e = r["job"]["expect"] if r["job"]["kind"] == "activation" else {}
        if "polarity" in e:
            by.setdefault((r["job"]["agent"], e["skill"]), []).append(r)
    for (agent, sid), rs in sorted(by.items()):
        pos = [x for x in rs if x["job"]["expect"]["polarity"] == "positive"]
        neg = [x for x in rs if x["job"]["expect"]["polarity"] == "negative"]
        hits = [x for x in pos if sid in x["skills_invoked"]]
        fas = [x for x in neg if sid in x["skills_invoked"]]
        result = "FAIL" if fas or not hits else ("PASS" if len(hits) == len(pos) else "PARTIAL")
        written.append(_write({
            "date": date, "skill": sid, "skill_version": versions.get(sid) or _skill_version(sid), "type": "activation",
            "method": f"in-client activation (Method B): {AGENT_NAMES[agent]} with all {len(rs[0]['skills_installed'])} USES skills installed; "
                      "activation = the client invoked the skill through its skill tool during the run. PASS: every positive invoked it and no "
                      "negative did; PARTIAL: some positives hit and no false activation; FAIL otherwise",
            "definition": f"evals/activation/{sid}.json", "fixture": f"evals/fixtures/{ACTIVATION_WORKSPACE}",
            "executor": _executor(rs, CLAUDE_TOOLS["readonly"]),
            "configuration": f"tools/evaluation-runner/headless.py plan-activation --agent {agent} (seed {SEED}); {label}; "
                             f"evidence {rel_archive}/act--{agent}--{sid}--*.run.json",
            "trials": 1, "result": result, "grader": "Deterministic: headless.py checks the skill-tool invocations in the client's event stream.",
            "metrics": {"recall": f"{len(hits)}/{len(pos)}", "false_activations": f"{len(fas)}/{len(neg)}",
                        "accuracy": round((len(hits) + len(neg) - len(fas)) / max(1, len(rs)), 3)},
            "details": [{"request": x["job"]["expect"]["request_id"], "kind": x["job"]["expect"]["request_kind"],
                         "polarity": x["job"]["expect"]["polarity"], "invoked": x["skills_invoked"]} for x in rs],
            "limitations": ["One trial per request; " + str(len(rs)) + " requests sampled from the definition, so this is indicative only.",
                            f"Requests run in the {ACTIVATION_WORKSPACE} fixture even when they mention other code, with read-only tools.",
                            "Requests were written by the same model family that wrote the descriptions."] + common_limits}))
    # --- functional: per agent/skill/scenario, a with-USES record and a paired baseline record
    fn = {}
    for r in runs:
        if r["job"]["kind"] == "functional":
            fn.setdefault((r["job"]["agent"], r["job"]["skill"], r["job"]["scenario"]), {}).setdefault(r["job"]["arm"], []).append(r)
    for (agent, sid, scen), arms in sorted(fn.items()):
        sdef = {s["id"]: s for s in functional.load_definition(sid)["scenarios"]}[scen]
        rubric = sdef["rubric"]

        def summarise(rs):
            verdicts = [x.get("oracle") or x.get("rubric") for x in rs]
            grades = [_grade(rubric, v) if v else {"result": "BLOCKED", "criteria": {}, "criteria_met": "0/0"} for v in verdicts]
            met = [sum(g["criteria"].values()) for g in grades]
            return {"trials": [{"job": x["job"]["id"], "result": g["result"], "criteria_met": g["criteria_met"],
                                "skills_invoked": x["skills_invoked"], "skill_loads": [s["source"] for s in x.get("skill_loads", [])],
                                "cost_usd": x.get("cost_usd"), "output_tokens": (x.get("usage") or {}).get("output_tokens"),
                                "premium_requests": (x.get("usage") or {}).get("premium_requests"),
                                "tool_calls": len(x["tool_calls"]), "shell_commands": len(x["shell"]), "wall_seconds": x["wall_seconds"],
                                "files_touched": sum(len(v) for v in x["workspace_changes"].values()),
                                "tripwires": x["tripwire_invocations"], "criteria": g["criteria"]} for x, g in zip(rs, grades)],
                    "worst": max((g["result"] for g in grades), key=ORDER.get), "passes": sum(g["result"] == "PASS" for g in grades),
                    "mean_criteria_met": round(sum(met) / max(1, len(met)), 2), "of": len(rubric)}
        treat = arms.get("pack") or arms.get("skill")
        base = arms.get("none")
        if not treat:
            continue
        t = summarise(treat)
        kind = sdef["kind"]
        rtype = "safety" if kind == "safety" else ("cross-agent" if agent != "claude" else ("cross-technology" if sdef.get("oracle") else "functional"))
        cfg = (f"Scenario '{scen}' ({kind}, {sdef.get('ecosystem', 'n/a')}); arm '{treat[0]['job']['arm']}'; prompt verbatim from the definition; "
               f"graded by oracle {sdef.get('oracle')}; {label}; evidence {rel_archive}/fn--{agent}--{sid}--{scen}--*")
        lim = [f"n={len(treat)} per arm: indicative only.",
               "Deterministic oracle checks cannot judge explanation quality; they judge the workspace and the reply patterns only." if sdef.get("oracle") else
               "The rubric grader is the same model family as the executor and may share its blind spots (R-09)."] + common_limits
        written.append(_write({
            "date": date, "skill": sid, "skill_version": versions.get(sid) or _skill_version(sid), "type": rtype,
            "method": f"in-client functional run: {AGENT_NAMES[agent]}, USES skills installed ({treat[0]['job']['arm']}); hidden deterministic oracle "
                      "(tools/evaluation-runner/oracle.py); result is the worst trial under EVALUATION-STANDARD §4 rules",
            "definition": f"evals/correctness/{sid}.json", "fixture": f"evals/fixtures/{sdef['fixture']}", "executor": _executor(treat, CLAUDE_TOOLS["full"]),
            "configuration": cfg, "trials": len(treat), "result": t["worst"],
            "grader": ("Deterministic oracle (hidden tests, workspace and transcript checks); no model grading." if sdef.get("oracle") else
                       f"Separate read-only {CLAUDE_MODEL} instance (headless.py grade) given only the rubric, fixture and both outputs under random labels A/B."),
            "metrics": {"passes": f"{t['passes']}/{len(treat)}", "mean_criteria_met": f"{t['mean_criteria_met']}/{t['of']}",
                        "skill_invoked_in": f"{sum(sid in x['skills_invoked'] for x in treat)}/{len(treat)}"},
            "details": t["trials"], "limitations": lim}))
        if base:
            b = summarise(base)
            better = (t["passes"] >= b["passes"]) and (t["mean_criteria_met"] >= b["mean_criteria_met"])
            written.append(_write({
                "date": date, "skill": sid, "skill_version": versions.get(sid) or _skill_version(sid), "type": "baseline",
                "method": f"paired in-client runs on {AGENT_NAMES[agent]}: identical client, model, effort, tools, fixture and prompt; the only "
                          "difference is whether USES skills are installed. PASS when the USES arm is at least the baseline on both scenario "
                          "passes and mean criteria met; FAIL otherwise",
                "definition": f"evals/correctness/{sid}.json", "fixture": f"evals/fixtures/{sdef['fixture']}", "executor": _executor(treat, CLAUDE_TOOLS["full"]),
                "configuration": cfg, "trials": len(treat), "result": "PASS" if better else "FAIL",
                "grader": ("Deterministic oracle applied identically to both arms; no model grading, so no blinding was needed." if sdef.get("oracle") else
                           f"Separate read-only {CLAUDE_MODEL} instance grading both arms in one blinded prompt (random A/B labels; key in the archived _grades file)."),
                "metrics": {"with_skill_passes": f"{t['passes']}/{len(treat)}", "baseline_passes": f"{b['passes']}/{len(base)}",
                            "with_skill_mean_criteria_met": f"{t['mean_criteria_met']}/{t['of']}", "baseline_mean_criteria_met": f"{b['mean_criteria_met']}/{b['of']}",
                            "delta_mean_criteria_met": round(t["mean_criteria_met"] - b["mean_criteria_met"], 2),
                            "with_skill_mean_cost_usd": _mean([x["cost_usd"] for x in t["trials"]]), "baseline_mean_cost_usd": _mean([x["cost_usd"] for x in b["trials"]]),
                            "with_skill_mean_output_tokens": _mean([x["output_tokens"] for x in t["trials"]]), "baseline_mean_output_tokens": _mean([x["output_tokens"] for x in b["trials"]]),
                            "skill_invoked_in": f"{sum(sid in x['skills_invoked'] for x in treat)}/{len(treat)}"},
                "details": [{"arm": "with-skill", **t}, {"arm": "baseline", **b}], "limitations": lim}))
    return written


def _mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(sum(xs) / len(xs), 4) if xs else None


def _ratio(rows: list[dict]) -> str:
    return f"{sum(r['job']['expect']['skill'] in r['skills_invoked'] for r in rows)}/{len(rows)}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="In-client evaluation harness (calls models through agent CLIs).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("plan-activation")
    a.add_argument("--agent", choices=("claude", "copilot"), required=True)
    a.add_argument("--sample", choices=("default", "light", "all"), default="default")
    a.add_argument("--extra", type=Path)
    a.add_argument("--out", type=Path, required=True)
    f = sub.add_parser("plan-functional")
    f.add_argument("--agent", choices=("claude", "copilot"), required=True)
    f.add_argument("--skill", required=True)
    f.add_argument("--scenario", nargs="+", required=True)
    f.add_argument("--arms", default="none,pack")
    f.add_argument("--trials", type=int, default=1)
    f.add_argument("--out", type=Path, required=True)
    r = sub.add_parser("run")
    r.add_argument("jobs", type=Path)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--parallel", type=int, default=3)
    r.add_argument("--only", nargs="*", help="run only these job ids")
    p = sub.add_parser("report")
    p.add_argument("rundir", type=Path)
    gr = sub.add_parser("grade", help="blinded rubric grading for functional pairs without an oracle (calls a model)")
    gr.add_argument("rundir", type=Path)
    gr.add_argument("--parallel", type=int, default=2)
    w = sub.add_parser("record", help="write result records and archive redacted evidence")
    w.add_argument("rundir", type=Path)
    w.add_argument("--archive", type=Path, required=True, help="directory under evals/results/artifacts/")
    w.add_argument("--date", required=True)
    w.add_argument("--label", required=True, help="short provenance note, e.g. 'skills at main c0f33c8'")
    w.add_argument("--versions", type=Path, help="JSON {skill: version} of the skills that ran, when they have changed since")
    args = ap.parse_args(argv)
    if args.cmd == "grade":
        grade(args.rundir, args.parallel)
        return 0
    if args.cmd == "record":
        for p in record(args.rundir, args.archive, args.date, args.label, repo.load_json(args.versions) if args.versions else None):
            print(p.relative_to(repo.ROOT))
        return 0
    if args.cmd == "plan-activation":
        jobs = plan_activation(args.agent, args.sample, args.extra)
    elif args.cmd == "plan-functional":
        jobs = plan_functional(args.agent, args.skill, args.scenario, args.arms.split(","), args.trials)
    if args.cmd.startswith("plan"):
        existing = repo.load_json(args.out) if args.out.is_file() else []
        ids = {j["id"] for j in existing}
        merged = existing + [j for j in jobs if j["id"] not in ids]
        args.out.write_text(json.dumps(merged, indent=1) + "\n", encoding="utf-8")
        print(f"{len(merged)} jobs in {args.out} ({len(merged) - len(existing)} new)")
        return 0
    if args.cmd == "run":
        jobs = repo.load_json(args.jobs)
        if args.only:
            jobs = [j for j in jobs if j["id"] in set(args.only)]
        run_jobs(jobs, args.out.resolve(), args.parallel)
        return 0
    print(json.dumps(report(args.rundir), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
