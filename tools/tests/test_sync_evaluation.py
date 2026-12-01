"""Rules of tools/evaluation-runner/sync_evaluation.py on synthetic result records."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("sync_under_test", ROOT / "tools" / "evaluation-runner" / "sync_evaluation.py")
se = importlib.util.module_from_spec(spec)
spec.loader.exec_module(se)

AGENT = {"agent": "Claude Code CLI (headless -p)"}


def rec(i, date, typ, result, scen="s1", skill="x"):
    return {"id": f"{date}-{skill}-{typ}-{i}", "date": date, "skill": skill, "type": typ, "result": result,
            "method": "in-client functional run", "executor": AGENT, "configuration": f"Scenario '{scen}' (normal); arm 'skill'"}


class SyncTests(unittest.TestCase):
    def test_latest_result_per_scenario_supersedes_older(self):
        d = se.derive("x", [rec(1, "2026-11-30", "functional", "FAIL"), rec(1, "2026-12-01", "functional", "PASS")])
        self.assertEqual(d["status"], "PASS")
        self.assertEqual(len(d["evidence"]), 2)  # superseded results stay as evidence

    def test_mixed_latest_results_are_partial_and_named(self):
        d = se.derive("x", [rec(1, "2026-12-01", "functional", "PASS"), rec(1, "2026-12-01", "safety", "FAIL", scen="s2")])
        self.assertEqual(d["status"], "PARTIAL")
        self.assertIn("2026-12-01-x-safety-1 (FAIL)", d["summary"])

    def test_no_records_is_not_run(self):
        self.assertEqual(se.derive("x", []), {"status": "NOT_RUN", "evidence": []})


if __name__ == "__main__":
    unittest.main()
