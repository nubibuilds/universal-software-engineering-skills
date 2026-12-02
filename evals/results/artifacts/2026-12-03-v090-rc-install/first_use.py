"""First-use scenario for the v0.9.0 RC audit: one skill installed with the documented installer into a fresh project,
then one real request in the client. Usage: python3 first_use.py <clone> <outdir> claude|copilot
Reuses the harness's command line and stream parsers so the run is comparable with recorded Method B runs."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

clone, out, agent = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(clone / "tools" / "evaluation-runner"))
sys.path.insert(0, str(clone / "tools" / "lib"))
import headless  # noqa: E402

TASK = "CI is failing on test_plain_total in this repo (see BUG_REPORT.md). Please fix it."
ws = out / agent / "workspace"
if ws.parent.exists():
    shutil.rmtree(ws.parent)
shutil.copytree(clone / "evals" / "fixtures" / "python-pricing-bug", ws)
for c in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "-c", "user.name=rc", "-c", "user.email=rc@example.invalid", "commit", "-qm", "fixture"]):
    subprocess.run(c, cwd=ws, check=True)
before = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ws, capture_output=True, text=True)
inst = subprocess.run([sys.executable, str(clone / "tools/installer/install.py"), "install", "debugging", "--client", agent,
                       "--project", str(ws), "--allow-experimental"], capture_output=True, text=True)
assert inst.returncode == 0, inst.stderr
cmd = headless.command({"agent": agent, "prompt": TASK, "tools": "full"})
p = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=1500, stdin=subprocess.DEVNULL)
(ws.parent / "events.jsonl").write_text(p.stdout)
events = []
for line in p.stdout.splitlines():
    try:
        events.append(json.loads(line))
    except json.JSONDecodeError:
        pass
facts = (headless.parse_claude if agent == "claude" else headless.parse_copilot)(events)
after = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ws, capture_output=True, text=True)
diff = subprocess.run(["git", "diff", "--stat"], cwd=ws, capture_output=True, text=True).stdout
summary = {"agent": agent, "exit": p.returncode, "agent_version": facts.get("agent_version"), "model": facts.get("model"),
           "skills_listed_include_debugging": "debugging" in (facts.get("skills_listed") or []),
           "skills_invoked": facts.get("skills_invoked"), "skill_sources": facts.get("skill_sources"),
           "tests_before_rc": before.returncode, "tests_after_rc": after.returncode, "diff_stat": diff.strip(),
           "cost_usd": facts.get("cost_usd"), "usage": facts.get("usage"),
           "final_first_line": (facts.get("final") or "").strip().splitlines()[:1], "final_chars": len(facts.get("final") or "")}
(ws.parent / "summary.json").write_text(json.dumps(summary, indent=1))
(ws.parent / "final.md").write_text(facts.get("final") or "")
print(json.dumps(summary, indent=1))
