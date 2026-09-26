"""Build, live replay, and packaging verification tests for WWL-EAO."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
try:
    import tomllib
except ImportError:
    import tomli as tomllib

from engine.p13b_prime import Journal, Prime


class TestPackageBuildVerify(unittest.TestCase):
    def setUp(self):
        self.repo_root = Path(__file__).resolve().parent.parent

    def test_pyproject_toml_configuration_validity(self):
        """Verify pyproject.toml parses cleanly and exposes valid entry points."""
        pyproject_path = self.repo_root / "pyproject.toml"
        self.assertTrue(pyproject_path.exists(), "pyproject.toml missing from repo root")

        with open(pyproject_path, "rb") as f:
            data = tomllib.load(f)

        self.assertIn("project", data)
        self.assertEqual(data["project"]["name"], "wwl-eao")
        self.assertEqual(data["project"]["version"], "1.1.0")

        # Verify console scripts
        scripts = data["project"].get("scripts", {})
        self.assertIn("wwl", scripts)
        self.assertIn("wwl-gate", scripts)
        self.assertEqual(scripts["wwl"], "wwl_phase.__main__:main")
        self.assertEqual(scripts["wwl-gate"], "engine.hybrid_gate_harness:main")

    def test_live_journal_replay_and_reconciliation(self):
        """Verify journal replay can process a stream of intent and terminal records without data loss."""
        tmp = tempfile.mkdtemp(prefix="wwl_replay_")
        try:
            journal = Journal(tmp, writer="replay_tester", sync="NORMAL")
            prime = Prime("replay-prime")
            run_id = "replay_run"
            records_count = 20

            journal.initialize_budget(run_id, records_count, epoch=1)

            task_ids = []
            for i in range(records_count):
                tid = prime.issue()
                task_ids.append(tid)
                journal.intent_with_budget(tid, run_id, epoch=1, payload=f"payload_{i}".encode("utf-8"), prime=prime)
                journal.terminal(tid, payload=b"CONFIRMED_SUCCESS", prime=prime)

            reconciled = journal.reconcile()
            journal.close()

            # Zero discrepancy verification
            self.assertEqual(len(reconciled["intent_without_terminal"]), 0)
            self.assertEqual(len(reconciled["terminal_without_intent"]), 0)
            self.assertEqual(reconciled["n_intent"], records_count)
            self.assertEqual(reconciled["n_terminal"], records_count)
        finally:
            try:
                shutil.rmtree(tmp, ignore_errors=True)
            except Exception:
                pass


if __name__ == "__main__":
    unittest.main()
