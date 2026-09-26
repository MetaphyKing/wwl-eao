"""Unit tests for wwl_phase.surfaces multi-surface reporting and telemetry."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from wwl_phase.surfaces import export_json_telemetry, export_markdown_report


class TestSurfaces(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_surfaces_test_")
        self.root = Path(self.tmp)

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_json_telemetry_generation(self):
        """Verify export_json_telemetry accurately aggregates phase calculations."""
        state_file = self.root / "wwl_state.json"
        state_file.write_text(
            json.dumps({
                "current_phase": 15,
                "active_spine": "BIBLE",
                "history": [
                    {"phase": 14, "slug": "test", "status": "GATED_COMPLETE"},
                    {"phase": 15, "slug": "bug-hunt", "status": "GATED_COMPLETE"}
                ]
            }),
            encoding="utf-8"
        )
        card_file = self.root / "wwl_run.json"
        card_file.write_text(
            json.dumps({
                "idea": "Telemetry Test Runner",
                "spine": "BIBLE",
                "locks": ["no-new-frameworks"]
            }),
            encoding="utf-8"
        )

        telemetry = export_json_telemetry(self.root)
        self.assertEqual(telemetry["idea"], "Telemetry Test Runner")
        self.assertEqual(telemetry["spine"], "BIBLE")
        self.assertEqual(telemetry["current_phase"], 15)
        self.assertEqual(telemetry["total_phases"], 20)
        self.assertEqual(telemetry["completion_percentage"], 75.0)
        self.assertEqual(telemetry["locks"], ["no-new-frameworks"])
        self.assertEqual(telemetry["history_count"], 2)
        self.assertIsNotNone(telemetry["last_history_entry"])

    def test_markdown_report_formatting(self):
        """Verify export_markdown_report formats valid Markdown with phase history table."""
        state_file = self.root / "wwl_state.json"
        state_file.write_text(
            json.dumps({
                "current_phase": 1,
                "active_spine": "BUILD",
                "history": [{"phase": 1, "slug": "system-summary", "timestamp": "2026-09-25T12:00:00Z", "status": "GATED_COMPLETE"}]
            }),
            encoding="utf-8"
        )
        card_file = self.root / "wwl_run.json"
        card_file.write_text(
            json.dumps({
                "idea": "Markdown Report Audit",
                "spine": "BUILD",
                "locks": []
            }),
            encoding="utf-8"
        )

        report = export_markdown_report(self.root)
        self.assertIn("# WWL-EAO Execution Audit Report", report)
        self.assertIn("Markdown Report Audit", report)
        self.assertIn("| P1 | `system-summary` |", report)
        self.assertIn("GATED_COMPLETE", report)


if __name__ == "__main__":
    unittest.main()
