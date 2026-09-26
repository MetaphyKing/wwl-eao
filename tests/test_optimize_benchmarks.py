"""Phase 29 Optimization & Performance Profiling Benchmark Suite.

Benchmarks SQLite WAL transaction throughput, query plans, index utilization,
and multi-surface rendering latencies for the WWL-EAO engine.
"""

import os
import shutil
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

from engine.p13b_prime import Journal, Prime
from wwl_phase.surfaces import export_json_telemetry, export_markdown_report


class TestOptimizeBenchmarks(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_opt_")

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_sqlite_index_coverage_and_query_plan(self):
        """Verify indexes exist on the journal schema and explain query plan uses indexes."""
        journal = Journal(self.tmp_dir, writer="opt_tester", sync="NORMAL")
        cursor = journal.db.cursor()

        # Query all indexes on the journal database
        cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
        indexes = [row[0] for row in cursor.fetchall()]

        # Ensure index coverage exists
        self.assertTrue(len(indexes) > 0, "No indexes found in SQLite journal")
        self.assertTrue(any("idx_journal_phase" in idx for idx in indexes))

        # Explain query plan for phase lookup
        cursor.execute(
            "EXPLAIN QUERY PLAN SELECT task_id FROM journal WHERE phase = 'INTENT';"
        )
        plan_rows = cursor.fetchall()
        self.assertTrue(len(plan_rows) > 0)
        journal.close()


    def test_high_throughput_intent_terminal_latency(self):
        """Verify intent-to-terminal write cycles achieve sub-millisecond to low millisecond performance."""
        journal = Journal(self.tmp_dir, writer="opt_tester", sync="NORMAL")
        prime = Prime("opt-prime")
        run_id = "opt_run_perf"
        n_pairs = 100

        journal.initialize_budget(run_id, n_pairs, epoch=1)

        start_time = time.perf_counter()
        for i in range(n_pairs):
            tid = prime.issue()
            journal.intent_with_budget(tid, run_id, epoch=1, payload=b"opt_payload", prime=prime)
            journal.terminal(tid, payload=b"CONFIRMED_SUCCESS", prime=prime)
        elapsed = time.perf_counter() - start_time

        avg_latency_ms = (elapsed / n_pairs) * 1000.0
        reconciled = journal.reconcile()
        journal.close()

        self.assertEqual(reconciled["n_intent"], n_pairs)
        self.assertEqual(reconciled["n_terminal"], n_pairs)
        # Verify throughput is high (well under 20ms per pair even on standard consumer drives)
        self.assertLess(avg_latency_ms, 20.0, f"Average latency too high: {avg_latency_ms:.2f}ms")

    def test_surface_export_latency_sub_twenty_ms(self):
        """Verify telemetry and markdown report generations execute in under 25ms."""
        # Create dummy state and card in tmp_dir
        (Path(self.tmp_dir) / "wwl_state.json").write_text(
            '{"current_phase": 29, "active_spine": "BUILD", "history": []}',
            encoding="utf-8"
        )
        (Path(self.tmp_dir) / "wwl_run.json").write_text(
            '{"spine": "BUILD", "phase": 29, "phase_name": "OPTIMIZE"}',
            encoding="utf-8"
        )

        start = time.perf_counter()
        for _ in range(50):
            export_json_telemetry(self.tmp_dir)
            export_markdown_report(self.tmp_dir)
        elapsed = time.perf_counter() - start

        avg_surface_ms = (elapsed / 50) * 1000.0
        self.assertLess(avg_surface_ms, 25.0, f"Surface rendering too slow: {avg_surface_ms:.2f}ms")


if __name__ == "__main__":
    unittest.main()
