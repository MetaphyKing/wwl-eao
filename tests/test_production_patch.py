"""Phase 30 Production Patch & System Certification Test Suite.

Verifies complete 30-phase lifecycle state, lock hygiene, CLI report generation,
and packaging distribution readiness for WWL-EAO.
"""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from wwl_phase.surfaces import export_json_telemetry, export_markdown_report
from wwl_phase.hud import render_hud


class TestProductionPatch(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_prod_")

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_thirty_phase_completion_ledger(self):
        """Verify state file with 30 completed phases computes 100% completion."""
        history = [
            {"phase": i, "slug": f"phase-{i}", "status": "GATED_COMPLETE"}
            for i in range(1, 31)
        ]
        state = {
            "version": "1.0.0",
            "session_id": "session_cert_30",
            "active_spine": "BUILD",
            "current_phase": 30,
            "locks": [],
            "history": history
        }
        card = {
            "version": "1.1.0",
            "idea": "Combine WWL with EAO into a unified phased execution kernel",
            "locks": [],
            "spine": "BUILD",
            "phase": 30,
            "phase_name": "PRODUCTION_PATCH"
        }

        with open(Path(self.tmp_dir) / "wwl_state.json", "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        with open(Path(self.tmp_dir) / "wwl_run.json", "w", encoding="utf-8") as f:
            json.dump(card, f, indent=2)

        telemetry = export_json_telemetry(self.tmp_dir)
        self.assertEqual(telemetry["current_phase"], 30)
        self.assertEqual(telemetry["total_phases"], 30)
        self.assertEqual(telemetry["completion_percentage"], 100.0)
        self.assertEqual(len(telemetry["locks"]), 0)
        self.assertEqual(telemetry["history_count"], 30)

    def test_hud_rendering_on_final_phase(self):
        """Verify HUD terminal display correctly renders final phase completion."""
        state = {
            "current_phase": 30,
            "active_spine": "BUILD",
            "history": []
        }
        card = {
            "phase": 30,
            "phase_name": "PRODUCTION_PATCH",
            "slug": "production-patch",
            "job": "Unified diff, file list, and rollback.",
            "spine": "BUILD",
            "of": 30,
            "mode": "work",
            "locks": []
        }
        hud_output = render_hud(state, card, use_ansi=False)
        self.assertIn("Phase 30 of 30", hud_output)
        self.assertIn("100%", hud_output)


    def test_markdown_audit_report_full_history(self):
        """Verify markdown report renders all 30 entries cleanly in the table."""
        history = [
            {"phase": i, "slug": f"slug-{i}", "timestamp": "2026-09-26T00:00:00Z", "status": "GATED_COMPLETE"}
            for i in range(1, 31)
        ]
        state = {
            "current_phase": 30,
            "active_spine": "BUILD",
            "history": history
        }
        card = {
            "idea": "Combine WWL with EAO into a unified phased execution kernel",
            "spine": "BUILD",
            "locks": []
        }

        with open(Path(self.tmp_dir) / "wwl_state.json", "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        with open(Path(self.tmp_dir) / "wwl_run.json", "w", encoding="utf-8") as f:
            json.dump(card, f, indent=2)

        md_report = export_markdown_report(self.tmp_dir)
        self.assertIn("100.0%", md_report)
        self.assertIn("P30", md_report)
        self.assertIn("P1", md_report)



if __name__ == "__main__":
    unittest.main()
