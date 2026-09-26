"""Unit tests for wwl_phase.hud and status CLI command."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from wwl_phase.hud import get_hud_summary, render_hud, render_progress_bar
from wwl_phase.__main__ import main


class TestHUD(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_hud_test_")
        self.root = Path(self.tmp)

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_progress_bar_rendering(self):
        """Verify ASCII progress bar proportions and bounds."""
        bar_0 = render_progress_bar(0, 30, width=10)
        self.assertEqual(bar_0, "[>         ] 0%")

        bar_half = render_progress_bar(15, 30, width=10)
        self.assertEqual(bar_half, "[=====>    ] 50%")

        bar_full = render_progress_bar(30, 30, width=10)
        self.assertEqual(bar_full, "[==========] 100%")

    def test_render_hud_formatting(self):
        """Verify HUD renders key metadata fields cleanly."""
        state = {
            "current_phase": 23,
            "active_spine": "BUILD",
            "history": [{"phase": 22, "slug": "engine"}]
        }
        card = {
            "idea": "Build ultra-reliable agent bridge",
            "spine": "BUILD",
            "locks": ["no-new-db"]
        }

        hud_text = render_hud(state, card, use_ansi=False)
        self.assertIn("WORK WORK LOOP - TERMINAL HUD", hud_text)
        self.assertIn("Build ultra-reliable agent bridge", hud_text)
        self.assertIn("Phase 23 of 30", hud_text)
        self.assertIn("no-new-db", hud_text)
        self.assertIn("P22 (engine)", hud_text)

    def test_get_hud_summary_file_resolution(self):
        """Verify get_hud_summary reads state and card files from root directory."""
        state_file = self.root / "wwl_state.json"
        state_file.write_text(json.dumps({"current_phase": 5, "active_spine": "BIBLE"}), encoding="utf-8")
        card_file = self.root / "wwl_run.json"
        card_file.write_text(json.dumps({"idea": "Test Product", "spine": "BIBLE", "locks": []}), encoding="utf-8")

        summary = get_hud_summary(self.root, use_ansi=False)
        self.assertIn("Phase 5 of 20", summary)
        self.assertIn("Test Product", summary)


if __name__ == "__main__":
    unittest.main()
