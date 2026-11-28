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


if __name__ == "__main__":
    unittest.main()
