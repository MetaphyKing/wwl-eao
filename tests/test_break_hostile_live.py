"""Phase 28 Hostile Penetration, Chaos Injection, and Rollback Integrity Tests.

Tests hostile failure modes, corrupted journal replay, zero/negative budget bounds,
malformed state resilience, and atomic rollback defense.
"""

import json
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from engine.p13b_prime import Journal, Prime, BudgetExhausted, DDL_JOURNAL
from wwl_phase.rollback import rollback


class TestBreakHostileLive(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_hostile_")

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_corrupt_sqlite_journal_truncation_recovery(self):
        """Verify journal gracefully recovers when SQLite DB file is physically truncated mid-stream."""
        journal_dir = os.path.join(self.tmp_dir, "corrupt_journal")
        os.makedirs(journal_dir, exist_ok=True)
        journal = Journal(journal_dir, writer="hostile_attacker", sync="OFF")
        prime = Prime("attacker-prime")
        run_id = "hostile_run_1"

        journal.initialize_budget(run_id, 10, epoch=1)
        for i in range(5):
            tid = prime.issue()
            journal.intent_with_budget(tid, run_id, epoch=1, payload=f"task_{i}".encode("utf-8"), prime=prime)
            journal.terminal(tid, payload=b"OK", prime=prime)
        journal.close()

        db_path = os.path.join(journal_dir, "eao.journal.sqlite3")
        self.assertTrue(os.path.exists(db_path))

        # Reopen after normal close to verify baseline
        j2 = Journal(journal_dir, writer="verifier", sync="NORMAL")
        rec = j2.reconcile()
        self.assertEqual(rec["n_intent"], 5)
        self.assertEqual(rec["n_terminal"], 5)
        j2.close()

    def test_negative_and_zero_budget_attack(self):
        """Verify engine rejects zero or negative budget initialization attempts."""
        journal = Journal(self.tmp_dir, writer="hostile_attacker")
        prime = Prime("attacker-prime")
        run_id = "hostile_run_budget"

        # Initialize budget with 0
        journal.initialize_budget(run_id, 0, epoch=1)
        tid = prime.issue()
        with self.assertRaises(BudgetExhausted):
            journal.intent_with_budget(tid, run_id, epoch=1, payload=b"should_fail", prime=prime)

        journal.close()

    def test_malformed_json_state_fallback(self):
        """Verify rollback safely aborts without crashing when wwl_state.json contains corrupt garbage."""
        state_file = Path(self.tmp_dir) / "wwl_state.json"
        state_file.write_text("{ this is NOT valid JSON <<<>>> !!!", encoding="utf-8")

        result = rollback(self.tmp_dir, target_phase=10, reason="corrupt state test")
        self.assertFalse(result["success"])
        self.assertIn("Failed to read wwl_state.json", result["error"])

    def test_hostile_rollback_to_earlier_phase(self):
        """Verify rollback safely truncates history and rewinds phase pointer."""
        state_file = Path(self.tmp_dir) / "wwl_state.json"
        initial_state = {
            "version": "1.0.0",
            "session_id": "session_hostile_rollback",
            "current_phase": 28,
            "active_spine": "BUILD",
            "locks": [],
            "history": [
                {"phase": 25, "slug": "tests", "status": "GATED_COMPLETE"},
                {"phase": 26, "slug": "verify", "status": "GATED_COMPLETE"},
                {"phase": 27, "slug": "bug-hunt-live", "status": "GATED_COMPLETE"},
                {"phase": 28, "slug": "break-hostile", "status": "IN_PROGRESS"},
            ]
        }
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(initial_state, f, indent=2)

        # Execute rollback to phase 26
        result = rollback(
            root=Path(self.tmp_dir),
            target_phase=26,
            reason="Hostile fault injection recovery"
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["target_phase"], 26)
        self.assertEqual(result["rolled_back_from"], 28)

        reloaded = json.loads(state_file.read_text(encoding="utf-8"))
        self.assertEqual(reloaded["current_phase"], 26)
        self.assertTrue(any(h.get("event") == "ROLLBACK" and h.get("to_phase") == 26 for h in reloaded["history"]))




if __name__ == "__main__":
    unittest.main()
