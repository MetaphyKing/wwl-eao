"""Unit and integration tests for engine.api.WWLSession."""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from engine.api import WWLSession


class TestEngineAPI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_api_test_")
        self.root = Path(self.tmp)
        os.environ["WWL_ROOT"] = str(self.root)

    def tearDown(self):
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_session_lifecycle_and_context_manager(self):
        """Verify WWLSession manages start, gate, budget, intent, and clean teardown."""
        with WWLSession(self.root, idea="Test API Session", spine="BIBLE", locks=["no new runtime"]) as session:
            # 1. Start run
            start_res = session.start()
            self.assertTrue(start_res["success"], start_res)
            self.assertEqual(start_res["phase"], 1)

            # 2. Budget and Intent
            run_id = "api_run_test"
            session.initialize_budget(run_id, amount=10, epoch=1)
            tid = session.record_intent(run_id, epoch=1, payload=b"intent_payload")
            self.assertTrue(tid.startswith("prime-api_session"))

            # 3. Terminal record
            session.record_terminal(tid, payload=b"terminal_success")
            reconcile_res = session.journal.reconcile()
            self.assertEqual(reconcile_res["n_intent"], 1)
            self.assertEqual(reconcile_res["n_terminal"], 1)

            # 4. Gate draft
            draft_file = self.root / "drafts" / "WWL-BIBLE-P01-summary.md"
            draft_file.parent.mkdir(parents=True, exist_ok=True)
            draft_file.write_text(
                "# WWL-BIBLE-P01: System Summary\n"
                "## 0. STATUS & BNS FOR PRIME\n"
                "Substantive draft content for testing the programmatic engine session API.\n"
                "Enough content density to cleanly clear all minimum byte thresholds.\n",
                encoding="utf-8"
            )

            publish_file = self.root / "outbox" / "WWL-BIBLE-P01-summary.md"
            publish_file.parent.mkdir(parents=True, exist_ok=True)

            gate_res = session.gate_artifact(
                draft_path=draft_file,
                phase=1,
                slug="summary",
                publish_path=publish_file,
            )
            self.assertTrue(gate_res["success"], gate_res)

            # 5. Close phase
            close_res = session.close_current_phase(phase=1, spine="BIBLE")
            self.assertTrue(close_res["success"], close_res)
            self.assertEqual(close_res["next_phase"], 2)

            # 6. Revert
            revert_res = session.revert(target_phase=0, reason="API test rollback")
            self.assertTrue(revert_res["success"], revert_res)
            self.assertEqual(session.get_state()["current_phase"], 0)


if __name__ == "__main__":
    unittest.main()
