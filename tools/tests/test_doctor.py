"""Tests for tools/doctor/doctor.py that need no client and make no model request."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("doctor_under_test", ROOT / "tools" / "doctor" / "doctor.py")
doctor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doctor)


class DoctorTests(unittest.TestCase):
    def test_levels_stay_separate_and_configured_reads_manifest(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            doctor.install.main(["install", "debugging", "--client", "copilot", "--project", str(tmp), "--allow-experimental"])
        (tmp / ".github" / "skills" / "mine").mkdir()
        r = doctor.diagnose(tmp, smoke=False, smoke_cl=False)
        rows = {c["id"]: c for c in r["clients"]}
        self.assertEqual(rows["copilot"]["configured"]["skills"], {"debugging": "installed", "mine": "foreign"})
        self.assertIsNone(rows["claude"]["configured"])
        self.assertTrue(all(c["smoke"] is None for c in r["clients"]))  # nothing is smoke-tested unless asked
        for exe in doctor.UNVERIFIED:
            self.assertEqual(rows[exe]["version"], "not checked (unverified client)")


if __name__ == "__main__":
    unittest.main()
