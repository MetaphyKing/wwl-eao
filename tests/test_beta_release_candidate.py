"""Beta Hardened Release Candidate: Cross-platform paths and configuration verification."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from engine.hybrid_gate_harness import WWLGatingHarness, WWLHarnessError
from wwl_phase.gate import path_inside


class TestBetaReleaseCandidate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_beta_rc_")
        self.root = Path(self.tmp)
        os.environ["WWL_ROOT"] = str(self.root)

    def tearDown(self):
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_cross_platform_path_resolution(self):
        """Verify path_inside handles mixed Windows and POSIX path separators and canonicalization."""
        # Forward slashes and backslashes
        inside_posix = str(self.root / "drafts" / "phase.md").replace("\\", "/")
        inside_win = str(self.root / "drafts" / "phase.md").replace("/", "\\")

        self.assertTrue(path_inside(self.root, inside_posix))
        self.assertTrue(path_inside(self.root, inside_win))

        # Relative traversal escaping root must evaluate False
        escaping = str(self.root / ".." / "external.md")
        self.assertFalse(path_inside(self.root, escaping))

    def test_custom_config_override_weights_and_regex(self):
        """Verify gating harness accurately loads and applies custom config overrides."""
        config_path = self.root / "wwl_config.json"
        custom_config = {
            "version": "1.0.0",
            "max_failed_attempts": 5,
            "lazy_regex_patterns": [
                r"\[custom_stub\]",
            ],
            "weights": {
                "S1_intent": 0.50,
                "S2_scope": 0.50,
                "S3_evidence": 0.0,
                "S4_completeness": 0.0,
                "S5_fit": 0.0,
                "S6_next": 0.0
            }
        }
        config_path.write_text(json.dumps(custom_config, indent=2), encoding="utf-8")

        harness = WWLGatingHarness(config_path=str(config_path))
        self.assertEqual(harness.config["max_failed_attempts"], 5)
        self.assertEqual(harness.config["weights"]["S1_intent"], 0.50)

        # Verify custom regex pattern is active
        draft_file = self.root / "draft.md"
        draft_file.write_text(
            "# WWL-BIBLE-P19-beta\n"
            "This draft contains [custom_stub] which must be rejected by the custom configuration.\n"
            "Adding sufficient padding to pass the minimum content density threshold of 100 bytes.\n",
            encoding="utf-8"
        )

        with self.assertRaises(WWLHarnessError) as ctx:
            harness.run_pass_1_programmatic(str(draft_file), target_phase_num=1)
        self.assertIn("Lazy placeholder", str(ctx.exception))

        if hasattr(harness, "journal") and harness.journal:
            harness.journal.close()

    def test_module_manifest_and_version_consistency(self):
        """Verify version consistency across run card schema and engine state."""
        harness = WWLGatingHarness()
        self.assertEqual(harness.state.get("version"), "1.0.0")
        if hasattr(harness, "journal") and harness.journal:
            harness.journal.close()


if __name__ == "__main__":
    unittest.main()
