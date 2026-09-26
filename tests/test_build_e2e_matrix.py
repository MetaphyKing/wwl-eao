"""End-to-End integration test matrix for the BUILD spine deliverables."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from engine.api import WWLSession
from wwl_phase.__main__ import main
from wwl_phase.hud import get_hud_summary
from wwl_phase.surfaces import export_json_telemetry, export_markdown_report


class TestBuildE2EMatrix(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_build_e2e_")
        self.root = Path(self.tmp)
        os.environ["WWL_ROOT"] = str(self.root)

    def tearDown(self):
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_full_build_spine_subsystems(self):
        """Exercises WWLSession, HUD, telemetry, and markdown reporting together in a unified run."""
        with WWLSession(self.root, idea="Full BUILD Matrix Verification", spine="BIBLE", locks=["core.verified"]) as session:
            # 1. Initialize run
            res_start = session.start()
            self.assertTrue(res_start["success"], res_start)

            # 2. Add draft and gate
            draft_file = self.root / "drafts" / "WWL-BIBLE-P01-summary.md"
            draft_file.parent.mkdir(parents=True, exist_ok=True)
            draft_file.write_text(
                "# WWL-BIBLE-P01: System Summary\n"
                "## 0. STATUS & BNS FOR PRIME\n"
                "Substantive draft content verifying the entire BUILD spine execution matrix.\n"
                "Exceeds minimum content density thresholds.\n",
                encoding="utf-8"
            )

            publish_file = self.root / "outbox" / "WWL-BIBLE-P01-summary.md"
            publish_file.parent.mkdir(parents=True, exist_ok=True)

            res_gate = session.gate_artifact(
                draft_path=draft_file,
                phase=1,
                slug="summary",
                publish_path=publish_file
            )
            self.assertTrue(res_gate["success"], res_gate)

            # 3. Close phase
            res_close = session.close_current_phase(phase=1, spine="BIBLE")
            self.assertTrue(res_close["success"], res_close)

            # 4. Verify HUD rendering reflects Phase 1 closed
            hud_text = get_hud_summary(self.root, use_ansi=False)
            self.assertIn("Phase 1 of 20", hud_text)
            self.assertIn("Full BUILD Matrix Verification", hud_text)
            self.assertIn("core.verified", hud_text)

            # 5. Verify JSON Telemetry calculation
            telemetry = export_json_telemetry(self.root)
            self.assertEqual(telemetry["current_phase"], 1)
            self.assertEqual(telemetry["total_phases"], 20)
            self.assertEqual(telemetry["completion_percentage"], 5.0)
            self.assertEqual(telemetry["locks"], ["core.verified"])

            # 6. Verify Markdown Audit Report
            report = export_markdown_report(self.root)
            self.assertIn("# WWL-EAO Execution Audit Report", report)
            self.assertIn("| P1 | `summary` |", report)
            self.assertIn("GATED_COMPLETE", report)

    def test_cli_status_subcommand_dispatch(self):
        """Verifies CLI main function properly handles status command flags."""
        with WWLSession(self.root, idea="CLI Dispatch Test", spine="BIBLE") as session:
            session.start()

        # Test CLI status dispatch
        exit_code_json = main(["status", "--root", str(self.root)])
        self.assertEqual(exit_code_json, 0)

        exit_code_hud = main(["status", "--root", str(self.root), "--hud"])
        self.assertEqual(exit_code_hud, 0)

        exit_code_md = main(["status", "--root", str(self.root), "--format", "markdown"])
        self.assertEqual(exit_code_md, 0)

        exit_code_tel = main(["status", "--root", str(self.root), "--format", "telemetry"])
        self.assertEqual(exit_code_tel, 0)


if __name__ == "__main__":
    unittest.main()
