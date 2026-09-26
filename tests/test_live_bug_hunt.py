"""Phase 27 Live Bug Hunt & Stress Verification Suite.

Tests live runtime constraints, out-of-order resolution, malformed payloads,
concurrency contention, and journal integrity under adversarial conditions.
"""

import json
import os
import shutil
import tempfile
import threading
import unittest
from pathlib import Path

from engine.p13b_prime import Journal, Prime, BudgetExhausted
from wwl_phase.gate import run_gate
from wwl_phase.surfaces import export_json_telemetry, export_markdown_report


class TestLiveBugHunt(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_bughunt_")
        self.journal_path = self.tmp_dir

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_out_of_order_terminal_event_bursts(self):
        """Verify journal gracefully handles non-sequential terminal resolutions."""
        journal = Journal(self.journal_path, writer="bughunt_tester", sync="NORMAL")
        prime = Prime("bughunt-prime")
        run_id = "bughunt_run_1"
        count = 15

        journal.initialize_budget(run_id, count, epoch=1)

        task_ids = []
        for i in range(count):
            tid = prime.issue()
            task_ids.append(tid)
            journal.intent_with_budget(tid, run_id, epoch=1, payload=f"task_{i}".encode("utf-8"), prime=prime)

        # Terminate in reverse order
        for tid in reversed(task_ids):
            journal.terminal(tid, payload=b"RESOLVED_REVERSE", prime=prime)

        reconciled = journal.reconcile()
        journal.close()

        self.assertEqual(len(reconciled["intent_without_terminal"]), 0)
        self.assertEqual(len(reconciled["terminal_without_intent"]), 0)
        self.assertEqual(reconciled["n_intent"], count)
        self.assertEqual(reconciled["n_terminal"], count)

    def test_binary_garbage_and_large_payload_handling(self):
        """Verify journal safely stores arbitrary raw binary payloads including null bytes and large blocks."""
        journal = Journal(self.journal_path, writer="bughunt_tester", sync="NORMAL")
        prime = Prime("bughunt-prime")
        run_id = "bughunt_run_2"
        journal.initialize_budget(run_id, 3, epoch=1)

        tid1 = prime.issue()
        null_bytes_payload = b"\x00\xff\xfe\x00\x01\x02\x03\x00"
        journal.intent_with_budget(tid1, run_id, epoch=1, payload=null_bytes_payload, prime=prime)
        journal.terminal(tid1, payload=b"NULL_OK", prime=prime)

        tid2 = prime.issue()
        large_payload = b"X" * (1024 * 1024)  # 1 MB blob
        journal.intent_with_budget(tid2, run_id, epoch=1, payload=large_payload, prime=prime)
        journal.terminal(tid2, payload=b"LARGE_OK", prime=prime)

        reconciled = journal.reconcile()
        journal.close()

        self.assertEqual(reconciled["n_intent"], 2)
        self.assertEqual(reconciled["n_terminal"], 2)
        self.assertEqual(len(reconciled["intent_without_terminal"]), 0)

    def test_multithreaded_concurrent_status_surfaces(self):
        """Verify generating telemetry and markdown reports under concurrent multithreaded requests."""
        dummy_state = {
            "current_phase": 27,
            "active_spine": "BUILD",
            "session_id": "test_session_hunt",
            "history": [
                {"phase": 26, "slug": "verify", "status": "GATED_COMPLETE"}
            ]
        }
        dummy_card = {
            "phase": 27,
            "phase_name": "BUG_HUNT_LIVE",
            "slug": "bug-hunt-live",
            "job": "Hunt against running constraints.",
            "spine": "BUILD",
            "of": 30
        }

        with open(Path(self.tmp_dir) / "wwl_state.json", "w", encoding="utf-8") as f:
            json.dump(dummy_state, f)
        with open(Path(self.tmp_dir) / "wwl_run.json", "w", encoding="utf-8") as f:
            json.dump(dummy_card, f)

        errors = []

        def worker(mode):
            try:
                for _ in range(25):
                    if mode == "json":
                        res = export_json_telemetry(self.tmp_dir)
                        if not res or res.get("current_phase") != 27:
                            raise ValueError(f"Invalid telemetry output: {res}")
                    else:
                        md = export_markdown_report(self.tmp_dir)
                        if not md or "BUG_HUNT_LIVE" not in md and "27" not in md:
                            raise ValueError("Invalid markdown report")
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=("json" if i % 2 == 0 else "md",)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0, f"Thread errors encountered: {errors}")


    def test_gate_rejection_on_missing_code_file(self):
        """Verify gate rejects code paths that resolve outside WWL_ROOT."""
        fake_draft = Path(self.tmp_dir) / "draft_test.md"
        with open(fake_draft, "w", encoding="utf-8") as f:
            f.write("# Dummy Draft\n\nSubstantive content line here.\n" * 20)

        pub_dest = Path(self.tmp_dir) / "published.md"
        outside_code = Path(self.tmp_dir).parent / "outside_code.py"
        result = run_gate(
            root=Path(self.tmp_dir),
            draft=fake_draft,
            phase=1,
            slug="system-summary",
            scores=None,
            publish=pub_dest,
            code=outside_code
        )

        self.assertFalse(result["success"])
        self.assertIn("resolves outside WWL_ROOT", result["error"])




if __name__ == "__main__":
    unittest.main()
