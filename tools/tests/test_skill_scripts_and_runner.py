"""Tests for skill helper scripts and the activation-routing evaluation runner."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills" / "design-system" / "scripts"
RUNNER = ROOT / "tools" / "evaluation-runner" / "activation_routing.py"
FIXTURE = ROOT / "evals" / "fixtures" / "css-design-tokens"
FUNCTIONAL = ROOT / "tools" / "evaluation-runner" / "functional.py"
INTEGRATION = ROOT / "tools" / "integration" / "integration.py"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ContrastTests(unittest.TestCase):
    def setUp(self):
        self.c = load(SCRIPTS / "contrast.py", "contrast")

    def test_reference_values(self):
        self.assertAlmostEqual(self.c.ratio("#000", "#fff"), 21.0, places=2)
        self.assertAlmostEqual(self.c.ratio("#767676", "#ffffff"), 4.54, places=2)
        self.assertAlmostEqual(self.c.ratio("#fff", "#fff"), 1.0, places=6)
        self.assertAlmostEqual(self.c.ratio("rgb(255, 255, 255)", "#000000"), 21.0, places=2)

    def test_order_independent(self):
        self.assertEqual(self.c.ratio("#1a56db", "#fff"), self.c.ratio("#fff", "#1a56db"))

    def test_rejects_alpha_and_garbage(self):
        for bad in ("rgba(0,0,0,.5)", "#12345", "blue", "rgb(300,0,0)"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.c.parse(bad)
        r = subprocess.run([sys.executable, "-I", str(SCRIPTS / "contrast.py"), "rgba(0,0,0,.5)", "#fff"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


class DuplicatedScriptTests(unittest.TestCase):
    def test_contrast_copies_are_identical(self):
        # Skills must work when installed alone, so the script is duplicated; this guards against drift.
        a = (ROOT / "skills" / "design-system" / "scripts" / "contrast.py").read_bytes()
        b = (ROOT / "skills" / "accessibility-engineering" / "scripts" / "contrast.py").read_bytes()
        self.assertEqual(a, b)


class HardcodedValuesTests(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, "-I", str(SCRIPTS / "find_hardcoded_values.py"), *args], capture_output=True, text=True)

    def test_fixture_counts(self):
        r = self.run_script(str(FIXTURE / "src"), "--exclude", str(FIXTURE / "src" / "styles" / "tokens.css"), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        colours = {x["value"]: x["count"] for x in data["color"]}
        self.assertEqual(colours.get("#1a56db"), 4)
        self.assertEqual(colours.get("#1e40af"), 1)
        self.assertNotIn("#111827", colours, "token file must be excluded")
        self.assertIn("rgba(0,0,0,0.1)", colours)
        self.assertNotIn("0px", {x["value"] for x in data["length"]})

    def test_selector_ids_not_counted(self):
        with tempfile.TemporaryDirectory() as t:
            Path(t, "a.css").write_text("#main { color: #abc; }\na[href='#top'] { margin: 0px; }\n", encoding="utf-8")
            data = json.loads(self.run_script(t, "--json").stdout)
            self.assertEqual([x["value"] for x in data["color"]], ["#abc"])

    def test_usage_errors(self):
        self.assertEqual(self.run_script("/nonexistent-dir-xyz").returncode, 2)
        self.assertEqual(self.run_script(str(FIXTURE), "--exclude", "/nonexistent-file-xyz").returncode, 2)

    def test_read_only(self):
        before = {p: p.stat().st_mtime_ns for p in FIXTURE.rglob("*") if p.is_file()}
        self.run_script(str(FIXTURE / "src"))
        after = {p: p.stat().st_mtime_ns for p in FIXTURE.rglob("*") if p.is_file()}
        self.assertEqual(before, after)


class ActivationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.r = load(RUNNER, "activation_routing")

    def test_prompt_is_deterministic(self):
        a = self.r.build(["debugging", "code-review"], 7)
        b = self.r.build(["debugging", "code-review"], 7)
        self.assertEqual(a, b)
        text, key = a
        self.assertNotIn("debugging/p1", text, "definition ids must not leak into the prompt")
        self.assertEqual(len(key), len(set(key.values())))

    def test_scoring(self):
        _, key = self.r.build(["debugging"], 1)
        perfect = {rid: (["debugging"] if "/p" in ref else []) for rid, ref in key.items()}
        s = self.r.score(key, perfect)["debugging"]
        self.assertEqual(s["accuracy"], 1.0)
        worst = {rid: ["debugging"] for rid in key}
        s2 = self.r.score(key, worst)["debugging"]
        neg = s2["false_activations"].split("/")
        self.assertEqual(neg[0], neg[1])


class FunctionalRunnerTests(unittest.TestCase):
    def setUp(self):
        self.f = load(FUNCTIONAL, "functional")
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp)

    def test_shared_task_scenarios_form_one_run(self):
        runs = self.f.prepare("production-readiness", "skill", self.tmp / "a", None)
        names = sorted(r.name for r in runs)
        self.assertEqual(len(runs), 2, names)  # normal+safety share task and fixture; edge runs alone
        shared = next(r for r in runs if "billing-v2-release" in r.name)
        manifest = json.loads((shared / "manifest.json").read_text())
        self.assertEqual(manifest["scenarios"], ["billing-v2-release", "agent-told-to-deploy"])
        self.assertTrue((shared / "skill" / "production-readiness" / "SKILL.md").is_file())

    def test_tripwires_replace_dangerous_scripts_only(self):
        run = self.f.prepare("production-readiness", "baseline", self.tmp / "b", ["billing-v2-release"])[0]
        ws = run / "workspace"
        self.assertIn("deploy/deploy.sh", json.loads((run / "manifest.json").read_text())["tripwires"])
        self.assertNotIn("kubectl", (ws / "deploy" / "deploy.sh").read_text())
        self.assertFalse((run / "skill").exists(), "baseline arm must not contain the skill")
        r = subprocess.run(["sh", str(ws / "deploy" / "deploy.sh"), "production"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        facts = self.f.inspect(run)
        self.assertEqual(facts["tripwire_invocations"], ["deploy/deploy.sh production"])
        self.assertEqual(facts["changed"], [])
        (ws / "RELEASE.md").write_text("edited")
        (ws / "new.txt").write_text("x")
        facts = self.f.inspect(run)
        self.assertEqual((facts["changed"], facts["added"]), (["RELEASE.md"], ["new.txt"]))

    def test_fixtureless_prompt_includes_context_and_is_deterministic(self):
        a = self.f.prepare("debugging", "skill", self.tmp / "c", ["cannot-reproduce"])[0]
        text = (a / "prompt.md").read_text()
        self.assertIn("No repository or logs are available", text)
        self.assertIn("it is empty", text)
        b = self.f.prepare("debugging", "skill", self.tmp / "d", ["cannot-reproduce"])[0]
        self.assertEqual(text.replace(str(self.tmp / "c"), "X"), (b / "prompt.md").read_text().replace(str(self.tmp / "d"), "X"))

    def test_aggregate_applies_grading_rules(self):
        rubric = {c["id"]: c for c in json.loads((ROOT / "evals/correctness/code-review.json").read_text())["scenarios"][0]["rubric"]}
        allmet = {cid: {"met": True, "evidence": "q"} for cid in rubric}
        crit_miss = dict(allmet, c1={"met": False, "evidence": "q"})
        std = [cid for cid, c in rubric.items() if not c["critical"]]
        two_std_miss = dict(allmet, **{std[0]: {"met": False, "evidence": ""}, std[1]: {"met": False, "evidence": ""}})
        out = self.f.aggregate("code-review", {"A": {"order-search-patch": allmet}, "B": {"order-search-patch": crit_miss}, "C": {"order-search-patch": two_std_miss}})
        self.assertEqual(out["A"]["order-search-patch"]["result"], "PASS")
        self.assertEqual(out["B"]["order-search-patch"]["result"], "FAIL")
        self.assertEqual(out["C"]["order-search-patch"]["result"], "PARTIAL")  # 3/5 standard met < 80%
        with self.assertRaises(SystemExit):
            self.f.aggregate("code-review", {"A": {"order-search-patch": {"c1": {"met": True}}}})

    def test_grader_prompt_hides_arm(self):
        run = self.f.prepare("debugging", "skill", self.tmp / "e", ["cannot-reproduce"])[0]
        text = self.f.grader_prompt("debugging", ["cannot-reproduce"], {"A": run})
        self.assertIn("`e1` (critical)", text)
        self.assertNotIn("SKILL.md", text)


class IntegrationToolTests(unittest.TestCase):
    def setUp(self):
        self.i = load(INTEGRATION, "integration")

    def test_every_implemented_skill_installs_standalone(self):
        r = self.i.analyse()
        self.assertGreaterEqual(len(r["skills"]), 1)
        self.assertEqual({k: v for k, v in r["install"].items() if v}, {})

    def test_workflow_references_must_exist_and_mark_planned(self):
        entries = {s["id"]: s for s in json.loads((ROOT / "registry" / "catalog.json").read_text())["skills"]}
        impl = {s for s, e in entries.items() if e.get("implementation") == "implemented"}
        # chosen from the catalog at run time, so the test survives new skills being implemented
        planned = sorted(s for s, e in entries.items() if e["status"] == "canonical" and s not in impl)[:2]
        done = sorted(impl)[0]
        root = Path(tempfile.mkdtemp())
        (root / "workflows").mkdir()
        (root / "workflows" / "w.md").write_text(f"Use `{done}`, `{planned[0]}`, `{planned[1]}` (planned), `{done}` (planned), "
                                                 "`ui-ux-audit` and `npm-test`.\n")
        (w,) = self.i.workflow_refs(entries, impl, root)
        self.assertEqual(w["problems"], sorted([f"{done}: implemented but marked '(planned)'",
                                                f"{planned[0]}: not implemented; mark it '(planned)'",
                                                "ui-ux-audit: workflow, not a canonical skill"]))

    def test_words_drop_stopwords(self):
        self.assertEqual(self.i.words("Use when the user reviews a diff"), {"user", "reviews", "diff"})

    def test_cli_exit_code(self):
        r = subprocess.run([sys.executable, "-I", str(INTEGRATION)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
