#!/usr/bin/env python3
"""Report what this machine can actually do with USES skills, keeping four levels of evidence apart.

    doctor.py [--project DIR] [--smoke] [--smoke-claude] [--json]

Levels (MASTER_PROMPT.md §25: a discovered executable is not proof that it works):
    discovered     the executable is on PATH
    version        the client's verified version command printed a version
    configured     USES skills are present in a client skill directory of --project (manifest checked)
    smoke-tested   a throwaway project with one installed skill was created and the client listed that skill

--smoke runs the Copilot check (`copilot skill list`, no model request). --smoke-claude runs one headless Claude Code
request on the cheapest model to read its init event, which uses your quota; it is never run implicitly.
Only clients whose commands USES has verified are probed beyond PATH lookup; others are reported as discovered only.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "lib"))
sys.path.insert(0, str(HERE.parents[1] / "installer"))
import install  # noqa: E402

# Verified in this repository (docs/verification/v0.3.0-evaluation-design.md §2-3, docs/getting-started/installation.md).
VERIFIED = {
    "claude": {"name": "Claude Code", "version": ["claude", "--version"], "dir": ".claude/skills"},
    "copilot": {"name": "GitHub Copilot CLI", "version": ["copilot", "version"], "dir": ".github/skills"},
}
# Looked up on PATH only. Executable names are the vendors' usual ones and are not verified here (B-004).
UNVERIFIED = {"codex": "OpenAI Codex CLI", "gemini": "Gemini CLI", "cursor-agent": "Cursor CLI", "opencode": "OpenCode"}
SMOKE_SKILL = "debugging"


def _run(cmd: list[str], cwd: Path | None = None, timeout: int = 60) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return -1, str(exc)


def _install_one(project: Path, client: str) -> None:
    with contextlib.redirect_stdout(sys.stderr):  # keep stdout clean for --json
        rc = install.main(["install", SMOKE_SKILL, "--client", client, "--project", str(project), "--allow-experimental"])
    if rc != 0:
        raise RuntimeError(f"installer exited {rc}")


def smoke_copilot() -> dict:
    with tempfile.TemporaryDirectory(prefix="uses-doctor-") as tmp:
        project = Path(tmp)
        _run(["git", "init", "-q"], cwd=project)
        _install_one(project, "copilot")
        rc, out = _run(["copilot", "skill", "list"], cwd=project)
        project_section = out.split("Builtin skills:")[0]
        ok = rc == 0 and f"  {SMOKE_SKILL} - " in project_section and ".uses" not in project_section
        return {"passed": ok, "detail": f"`copilot skill list` exit {rc}; {SMOKE_SKILL} listed as project skill: {ok}"}


def smoke_claude() -> dict:
    with tempfile.TemporaryDirectory(prefix="uses-doctor-") as tmp:
        project = Path(tmp)
        _run(["git", "init", "-q"], cwd=project)
        _install_one(project, "claude")
        rc, out = _run(["claude", "-p", "Reply with the single word OK.", "--output-format", "stream-json", "--verbose",
                        "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
                        "--model", "claude-haiku-5-5", "--tools", "Read"], cwd=project, timeout=180)
        skills = None
        for line in out.splitlines():
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("type") == "system" and e.get("subtype") == "init":
                skills = e.get("skills", [])
        ok = skills is not None and SMOKE_SKILL in skills and ".uses" not in skills
        return {"passed": ok, "detail": f"init event skills include {SMOKE_SKILL}: {ok}" if skills is not None else f"no init event (exit {rc})"}


def configured(project: Path, rel: str) -> dict | None:
    dest = project / rel
    if not dest.is_dir():
        return None
    try:
        man = install.load_manifest(dest)
    except install.InstallError as exc:  # tampered or foreign state: report it, never act on it
        return {"dir": str(dest), "skills": {}, "error": str(exc)}
    states = {sid: install.state_of(dest, sid, man) for sid in sorted(set(man["skills"]) | {p.name for p in dest.iterdir() if p.is_dir() and p.name != install.STATE_DIR})}
    return {"dir": str(dest), "skills": states}


def diagnose(project: Path, smoke: bool, smoke_cl: bool) -> dict:
    report = {"platform": f"{platform.system()} {platform.release()} {platform.machine()}",
              "python": platform.python_version(), "python_ok": sys.version_info >= (3, 10),
              "git": (_run(["git", "--version"])[1].strip() or None) if shutil.which("git") else None, "clients": []}
    for cid, c in VERIFIED.items():
        path = shutil.which(cid)
        row = {"id": cid, "name": c["name"], "discovered": path, "version": None, "configured": None, "smoke": None}
        if path:
            rc, out = _run(c["version"])
            row["version"] = out.strip().splitlines()[0] if rc == 0 and out.strip() else None
        row["configured"] = configured(project, c["dir"])
        if path and cid == "copilot" and smoke:
            row["smoke"] = smoke_copilot()
        if path and cid == "claude" and smoke_cl:
            row["smoke"] = smoke_claude()
        report["clients"].append(row)
    for exe, name in UNVERIFIED.items():
        report["clients"].append({"id": exe, "name": name, "discovered": shutil.which(exe), "version": "not checked (unverified client)",
                                  "configured": None, "smoke": None})
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--project", default=".", help="project whose client skill directories to inspect")
    ap.add_argument("--smoke", action="store_true", help="install one skill in a throwaway project and check Copilot lists it")
    ap.add_argument("--smoke-claude", action="store_true", help="same for Claude Code; sends one model request (uses quota)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = diagnose(Path(a.project).expanduser().resolve(), a.smoke, a.smoke_claude)
    if a.json:
        print(json.dumps(r, indent=1))
    else:
        print(f"platform  {r['platform']}\npython    {r['python']} ({'ok' if r['python_ok'] else 'need >= 3.10'})\ngit       {r['git'] or 'not found (needed only for --ref installs)'}")
        for c in r["clients"]:
            print(f"\n{c['name']}\n  discovered    {c['discovered'] or 'no'}")
            if c["discovered"]:
                print(f"  version       {c['version'] or 'version command failed'}")
            if c["configured"]:
                print(f"  configured    {c['configured']['dir']}: " + (c["configured"].get("error") or ", ".join(f"{k} ({v})" for k, v in c["configured"]["skills"].items()) or "empty"))
            if c["smoke"]:
                print(f"  smoke-tested  {'PASS' if c['smoke']['passed'] else 'FAIL'}: {c['smoke']['detail']}")
    failed = [c for c in r["clients"] if c["smoke"] and not c["smoke"]["passed"]]
    return 1 if failed or not r["python_ok"] else 0


if __name__ == "__main__":
    sys.exit(main())
