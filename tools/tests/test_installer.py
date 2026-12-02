"""Black-box tests of tools/installer/install.py in isolated temporary destinations.

Covers install, dry-run, conflict handling, modification detection, update, version pinning (git ref + pin),
uninstall and rollback. Nothing outside a temporary directory is written.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "installer" / "install.py"
# A commit at which skills/debugging exists with different content than today (v0.1.0 pilot).
OLD_REF = "125eaf2"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(TOOL), *args], capture_output=True, text=True, cwd=ROOT)


def tree(d: Path) -> dict:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()} if d.exists() else {}


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.dest = self.tmp / "skills"

    def man(self) -> dict:
        return json.loads((self.dest / ".uses" / "manifest.json").read_text())

    def test_single_skill_install_needs_opt_in_and_copies_exactly(self):
        r = run("install", "debugging", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 2)
        self.assertIn("--allow-experimental", r.stderr)
        self.assertFalse(self.dest.exists())
        r = run("install", "debugging", "--dest", str(self.dest), "--allow-experimental")
        self.assertEqual(r.returncode, 0, r.stderr)
        src = {k: v for k, v in tree(ROOT / "skills" / "debugging").items() if "__pycache__" not in k and not k.endswith(".DS_Store")}
        self.assertEqual(tree(self.dest / "debugging"), src)
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()), [".uses", "debugging"])
        self.assertIn("debugging", self.man()["skills"])

    def test_dry_run_changes_nothing(self):
        r = run("install", "--pack", "essential", "--dest", str(self.dest), "--allow-experimental", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("~ debugging", r.stdout)
        self.assertFalse(self.dest.exists())

    def test_several_packs_and_skills_in_one_command(self):
        r = run("install", "--pack", "backend", "--pack", "delivery", "system-design", "--dest", str(self.dest), "--allow-experimental")
        self.assertEqual(r.returncode, 0, r.stderr)
        packs = {p["id"]: p for p in json.loads((ROOT / "registry" / "packs.json").read_text())["packs"]}
        want = set(packs["backend"]["skills"]) | set(packs["delivery"]["skills"]) | {"system-design"}
        self.assertEqual(set(self.man()["skills"]), want)

    def test_experimental_pack_needs_opt_in(self):
        r = run("install", "--pack", "essential", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 2)
        self.assertIn("experimental", r.stderr)

    def test_foreign_directory_is_a_conflict_and_untouched(self):
        own = self.dest / "debugging"
        own.mkdir(parents=True)
        (own / "SKILL.md").write_text("my own skill\n")
        r = run("install", "debugging", "code-review", "--dest", str(self.dest), "--allow-experimental")
        self.assertEqual(r.returncode, 1)
        self.assertIn("not installed by USES", r.stderr)
        self.assertEqual((own / "SKILL.md").read_text(), "my own skill\n")
        self.assertTrue((self.dest / "code-review" / "SKILL.md").is_file())  # the non-conflicting skill still installs
        r = run("uninstall", "debugging", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 1)
        self.assertTrue(own.exists())

    def test_modified_skill_is_protected_and_force_keeps_a_backup(self):
        run("install", "debugging", "--dest", str(self.dest), "--allow-experimental")
        skill = self.dest / "debugging" / "SKILL.md"
        skill.write_text(skill.read_text() + "\nlocal note\n")
        self.assertIn("modified", run("status", "--dest", str(self.dest)).stdout)
        r = run("update", "debugging", "--dest", str(self.dest), "--ref", OLD_REF)
        self.assertEqual(r.returncode, 1)
        self.assertIn("local note", skill.read_text())
        r = run("uninstall", "debugging", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 1)
        self.assertTrue(skill.exists())
        r = run("update", "debugging", "--dest", str(self.dest), "--ref", OLD_REF, "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("local note", skill.read_text())
        r = run("rollback", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("local note", skill.read_text())

    def test_pinned_version_survives_bulk_update_and_explicit_update_moves_it(self):
        r = run("install", "debugging", "production-readiness", "--dest", str(self.dest), "--allow-experimental", "--ref", OLD_REF, "--pin")
        self.assertEqual(r.returncode, 0, r.stderr)
        old = tree(self.dest / "debugging")
        self.assertNotEqual(old, tree(ROOT / "skills" / "debugging"))
        self.assertTrue(self.man()["skills"]["debugging"]["source"].startswith(f"git:{OLD_REF}@"))
        r = run("update", "--dest", str(self.dest))
        self.assertIn("pinned", r.stdout)
        self.assertEqual(tree(self.dest / "debugging"), old)
        self.assertIn("update available", run("status", "--dest", str(self.dest)).stdout)
        run("unpin", "production-readiness", "--dest", str(self.dest))
        run("update", "--dest", str(self.dest))
        self.assertFalse(self.man()["skills"]["production-readiness"]["pinned"])
        self.assertEqual(self.man()["skills"]["production-readiness"]["source"], "working-tree")
        self.assertEqual(tree(self.dest / "debugging"), old)  # still pinned
        r = run("update", "debugging", "--dest", str(self.dest))  # named explicitly: moves, stays pinned
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.man()["skills"]["debugging"]["source"], "working-tree")
        self.assertTrue(self.man()["skills"]["debugging"]["pinned"])

    def test_uninstall_then_rollback_restores_files_and_manifest(self):
        run("install", "debugging", "--dest", str(self.dest), "--allow-experimental")
        before, man = tree(self.dest / "debugging"), self.man()
        r = run("uninstall", "debugging", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.dest / "debugging").exists())
        self.assertEqual(self.man()["skills"], {})
        self.assertEqual(run("rollback", "--dest", str(self.dest)).returncode, 0)
        self.assertEqual(tree(self.dest / "debugging"), before)
        self.assertEqual(self.man(), man)

    def test_rollback_of_first_install_leaves_no_skill(self):
        run("install", "debugging", "--dest", str(self.dest), "--allow-experimental")
        self.assertEqual(run("rollback", "--dest", str(self.dest)).returncode, 0)
        self.assertFalse((self.dest / "debugging").exists())
        self.assertFalse((self.dest / ".uses" / "manifest.json").exists())
        self.assertEqual(run("rollback", "--dest", str(self.dest)).returncode, 2)  # nothing left to undo

    def test_client_preset_and_unsafe_inputs(self):
        r = run("install", "debugging", "--client", "copilot", "--project", str(self.tmp), "--allow-experimental")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.tmp / ".github" / "skills" / "debugging" / "SKILL.md").is_file())
        self.assertEqual(run("install", "../etc", "--dest", str(self.dest), "--allow-experimental").returncode, 2)
        self.assertEqual(run("install", "debugging", "--dest", str(self.dest), "--allow-experimental", "--ref", "--upload-pack=x").returncode, 2)
        self.assertEqual(run("install", "debugging", "--dest", str(ROOT / "skills"), "--allow-experimental").returncode, 2)
        self.assertEqual(run("install", "no-such-skill", "--dest", str(self.dest), "--allow-experimental").returncode, 2)

    def test_force_update_restores_a_modified_skill_when_the_source_is_unchanged(self):
        # v0.9.0 RC audit, defect INS-01: update --force reported "up to date" and kept the local edit.
        run("install", "debugging", "--dest", str(self.dest), "--allow-experimental")
        skill = self.dest / "debugging" / "SKILL.md"
        skill.write_text(skill.read_text() + "\nlocal note\n")
        r = run("update", "--dest", str(self.dest), "--force")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("local note", skill.read_text())
        self.assertIn("installed", run("status", "--dest", str(self.dest)).stdout)
        r = run("rollback", "--dest", str(self.dest))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("local note", skill.read_text())

    def test_tampered_state_cannot_reach_outside_the_destination(self):
        # v0.9.0 RC audit, defect SEC-01: skill ids read from .uses/ state were joined to DEST unchecked, so a crafted
        # backup or manifest (for example committed in a cloned project) made rollback or uninstall delete other paths.
        victim = self.tmp / "victim"
        victim.mkdir()
        (victim / "keep.txt").write_text("keep")
        snap = self.dest / ".uses" / "backups" / "1"
        snap.mkdir(parents=True)
        for bad in ("../victim", str(victim)):
            (snap / "meta.json").write_text(json.dumps({"op": "install", "skills": [bad], "present": [], "time": "t", "had_manifest": False}))
            r = run("rollback", "--dest", str(self.dest))
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("invalid skill id", r.stderr)
            self.assertTrue((victim / "keep.txt").is_file())
        shutil.rmtree(self.dest / ".uses")
        files = {"keep.txt": __import__("hashlib").sha256(b"keep").hexdigest()}
        (self.dest / ".uses").mkdir(parents=True)
        (self.dest / ".uses" / "manifest.json").write_text(json.dumps(
            {"schema_version": "1.0.0", "skills": {"../victim": {"version": "0", "source": "s", "pinned": False, "files": files, "installed": "x"}}}))
        for cmd in (["uninstall", "../victim"], ["status"], ["update"], ["pin", "debugging"]):
            r = run(*cmd, "--dest", str(self.dest))
            self.assertEqual(r.returncode, 2, (cmd, r.stdout, r.stderr))
            self.assertTrue((victim / "keep.txt").is_file(), cmd)


if __name__ == "__main__":
    unittest.main()
