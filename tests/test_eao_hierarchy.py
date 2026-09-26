"""Tests for EAO Ephemeral Hierarchy, Demand-Paced Instantiation, and Auto-Healing."""

import os
import shutil
import tempfile
import unittest

from engine.eao_hierarchy import (
    TeamBrainAgent,
    MiddleManager,
    Subagent,
    LifecycleState,
    AutoHealAction,
)


class TestEAOHierarchy(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_hier_")

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_ephemeral_lifecycle_and_teardown(self):
        """Verify SA dies after reporting to MM, MM dies after reporting to TBA, and TBA survives."""
        tba = TeamBrainAgent("Aura", self.tmp_dir)
        run_id = "run_hier_1"
        tba.allocate_run(run_id, total_budget=10)

        mm = tba.spawn_middle_manager(run_id, batch_budget=5)
        self.assertEqual(mm.state, LifecycleState.ACTIVE)

        tasks = [
            {"task_num": 1, "action": "inspect"},
            {"task_num": 2, "action": "verify"},
        ]

        def task_worker(task):
            return {"echo": task["action"], "status": "OK"}

        # Dispatch multi-task batch
        reports = mm.dispatch_demand_paced(tasks, task_worker)
        self.assertEqual(len(reports), 2)

        # Verify all child subagents are DEAD
        for sa in mm.subagents:
            self.assertEqual(sa.state, LifecycleState.DEAD)

        # MM aggregates, reports to TBA, and dies
        tba_summary = tba.receive_mm_report_and_teardown(mm)
        self.assertEqual(mm.state, LifecycleState.DEAD)
        self.assertEqual(tba_summary["status"], "AGGREGATED_SUCCESS")
        self.assertEqual(tba_summary["tasks_completed"], 2)

        # TBA survives and reports to Prime Orchestrator
        po_report = tba.finalize_and_report_to_po(run_id)
        self.assertEqual(po_report["tba_status"], "SURVIVED_HEALTHY")
        self.assertEqual(tba.state, LifecycleState.ACTIVE)
        tba.close()

    def test_demand_paced_single_task_zero_subagent_overhead(self):
        """Verify single-task batch runs direct in-thread with 0 child subagents spawned."""
        tba = TeamBrainAgent("Aura", self.tmp_dir)
        run_id = "run_demand_single"
        tba.allocate_run(run_id, total_budget=5)

        mm = tba.spawn_middle_manager(run_id, batch_budget=2)

        # Single task
        tasks = [{"task_num": 1, "action": "single_fast_job"}]
        reports = mm.dispatch_demand_paced(tasks, lambda t: {"result": "done"})

        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["subagent_id"], "direct_in_thread")
        # Subagents list must be empty because none were instanced
        self.assertEqual(len(mm.subagents), 0)

        tba.receive_mm_report_and_teardown(mm)
        tba.close()

    def test_budget_exhaustion_auto_healing(self):
        """Verify that when an MM runs out of budget, it heals via parent reserve grant or sequential fallback."""
        tba = TeamBrainAgent("Aura", self.tmp_dir)
        run_id = "run_auto_heal"
        # Allocate initial budget of 2
        tba.allocate_run(run_id, total_budget=2)
        # TBA has reserve escrow pool of 100

        mm = tba.spawn_middle_manager(run_id, batch_budget=2)

        # Send 4 tasks (exceeding initial batch budget of 2)
        tasks = [{"task_id": i} for i in range(4)]
        reports = mm.dispatch_demand_paced(tasks, lambda t: {"processed": True})

        # All 4 tasks must complete successfully without crashing
        self.assertEqual(len(reports), 4)
        for r in reports:
            self.assertEqual(r["status"], "COMPLETED")

        summary = tba.receive_mm_report_and_teardown(mm)
        self.assertEqual(summary["tasks_completed"], 4)
        tba.close()


if __name__ == "__main__":
    unittest.main()
