"""Tests for Lockglass Compounding Beneficial Chain (CBC) & Predictive Kernel."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from engine.lockglass import (
    LockglassKernel,
    WorldEffectDenied,
    ARMED_EDGES,
    InfluenceBrief,
    CalibrationReceipt,
)


class TestLockglassCBC(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="wwl_lockglass_")
        self.kernel = LockglassKernel(self.tmp_dir)

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp_dir, ignore_errors=True)
        except Exception:
            pass

    def test_armed_edges_span_bible_and_build(self):
        """Verify armed edges cover key causal connections across both BIBLE and BUILD spines."""
        bible_edges = [e for e in ARMED_EDGES if e[3] == "BIBLE"]
        build_edges = [e for e in ARMED_EDGES if e[3] == "BUILD"]

        self.assertGreaterEqual(len(bible_edges), 5)
        self.assertGreaterEqual(len(build_edges), 4)

        # Confirm canonical P03 -> P08 edge
        edge_03_08 = self.kernel.is_armed_source(3, "BIBLE")
        self.assertIsNotNone(edge_03_08)
        self.assertEqual(edge_03_08[1], 8)

        # Confirm BUILD edge P23 -> P28
        edge_23_28 = self.kernel.is_armed_source(23, "BUILD")
        self.assertIsNotNone(edge_23_28)
        self.assertEqual(edge_23_28[1], 28)

    def test_world_effect_denied_in_shadow_plane(self):
        """Verify attempting real world effects on assumptive shadow plane raises WorldEffectDenied."""
        edge = (3, 8, "BREAK_TO_IMPROVE", "BIBLE")
        with self.assertRaises(WorldEffectDenied):
            self.kernel.execute_assumptive_shadow(
                edge,
                dimensions=["syntax_budget", "windows_locks"],
                forecasts=["risk of unhandled WinError 32 on swap"],
                allow_world_effects=True,  # Prohibited!
            )

    def test_assumptive_shadow_brief_generation(self):
        """Verify shadow simulation writes influence brief strictly to scratch/papr/."""
        edge = (3, 8, "BREAK_TO_IMPROVE", "BIBLE")
        brief = self.kernel.execute_assumptive_shadow(
            edge,
            dimensions=["syntax_budget", "windows_locks"],
            forecasts=["risk of unhandled WinError 32 on swap"],
            allow_world_effects=False,
        )

        self.assertEqual(brief.source_phase, 3)
        self.assertEqual(brief.target_phase, 8)

        # Verify brief file exists in scratch/papr/
        loaded_brief = self.kernel.read_influence_brief(3, 8)
        self.assertIsNotNone(loaded_brief)
        self.assertEqual(loaded_brief.edge_name, "BREAK_TO_IMPROVE")
        self.assertIn("windows_locks", loaded_brief.dimensions)

    def test_axis_s7_lookahead_evaluation(self):
        """Verify Axis S7 requires LOOKAHEAD tag and forecast reference."""
        # Failing draft: no LOOKAHEAD
        failing_draft = "# Phase 03 Draft\nStandard break analysis without tags."
        ok_s7, reason = self.kernel.evaluate_axis_s7(3, "BIBLE", failing_draft)
        self.assertFalse(ok_s7)
        self.assertIn("Missing mandatory [LOOKAHEAD]", reason)

        # Passing draft: includes LOOKAHEAD tag and forecast reference
        passing_draft = (
            "# Phase 03 Draft [LOOKAHEAD]\n"
            "Influence Brief incorporated: Forecast on downstream Phase 08 IMPROVE tightening dimensions."
        )
        ok_s7, reason = self.kernel.evaluate_axis_s7(3, "BIBLE", passing_draft)
        self.assertTrue(ok_s7)

    def test_axis_s8_calibration_receipt_evaluation(self):
        """Verify Axis S8 requires explicit KEEP / REVISE / DISCARD calibration receipt."""
        # Failing draft: no receipt
        failing_target_draft = "# Phase 08 Draft\nImplementing improvements directly."
        ok_s8, reason = self.kernel.evaluate_axis_s8(8, "BIBLE", failing_target_draft)
        self.assertFalse(ok_s8)
        self.assertIn("Calibration Receipt", reason)

        # Passing draft: has calibration receipt with explicit KEEP/REVISE/DISCARD
        passing_target_draft = (
            "# Phase 08 Draft\n"
            "## Calibration Receipt for P03->P08 Forecast:\n"
            "- Dimension: Windows file lock contention -> KEEP (applied exponential backoff)\n"
            "- Dimension: Mock ast parser -> REVISE (upgraded to AntiLazyVisitor)\n"
            "- Dimension: Unbounded token budget -> DISCARD (handled in WAL schema)\n"
        )
        ok_s8, reason = self.kernel.evaluate_axis_s8(8, "BIBLE", passing_target_draft)
        self.assertTrue(ok_s8)


if __name__ == "__main__":
    unittest.main()
