"""Alpha Minimal Shippable Engine: Clean-room end-to-end integration test."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from wwl_phase.bind import bind
from wwl_phase.gate import run_gate
from wwl_phase.parse_start import parse_prompt
from wwl_phase.rollback import rollback
from wwl_phase.token import close_phase


class TestAlphaE2EIsolated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_alpha_e2e_")
        self.root = Path(self.tmp)
        os.environ["WWL_ROOT"] = str(self.root)

    def tearDown(self):
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_clean_room_full_lifecycle(self):
        """Execute complete WWL-EAO engine lifecycle in an isolated sandbox from scratch."""
        # 1. Parse prompt
        prompt = (
            "WWL/1.1.0\n"
            "[IDEA] Build high-velocity messaging kernel\n"
            "[LOCKS] no new runtime\n"
            "[SPINE] BIBLE\n"
            "[NEXT] Proceed Phase 01 IDEA\n"
        )
        parsed = parse_prompt(prompt)
        self.assertTrue(parsed["success"], parsed)
        self.assertEqual(parsed["idea"], "Build high-velocity messaging kernel")
        self.assertEqual(parsed["spine"], "BIBLE")

        # 2. Bind initial phase (start action)
        bound = bind(
            self.root,
            action="start",
            idea=parsed["idea"],
            spine=parsed["spine"],
            locks=parsed["locks"],
        )
        self.assertTrue(bound["success"], bound)
        self.assertEqual(bound["phase"], 1)

        # Verify run file created on disk
        state_path = self.root / "wwl_state.json"
        run_card_path = self.root / "wwl_run.json"
        self.assertTrue(run_card_path.exists())

        # 3. Create substantive draft and code file
        code_file = self.root / "engine.py"
        code_file.write_text(
            "def process_message(msg: str) -> str:\n"
            "    sanitized = msg.strip().lower()\n"
            "    return f'processed:{sanitized}'\n",
            encoding="utf-8",
        )

        drafts_dir = self.root / "drafts"
        drafts_dir.mkdir(parents=True, exist_ok=True)
        draft_file = drafts_dir / "WWL-BIBLE-P01-summary.md"
        draft_file.write_text(
            "# WWL-BIBLE-P01: System Summary\n\n"
            "## 0. STATUS & BNS FOR PRIME\n"
            "Clean-room alpha execution test verifying end-to-end pipeline.\n"
            "All components operational.\n",
            encoding="utf-8",
        )

        # 4. Gate draft and code file
        outbox_dir = self.root / "outbox"
        publish_file = outbox_dir / "WWL-BIBLE-P01-summary.md"

        gate_res = run_gate(
            self.root,
            str(draft_file),
            phase=1,
            slug="summary",
            scores=None,
            publish=str(publish_file),
            dry_run=False,
            code=str(code_file),
        )
        self.assertTrue(gate_res["success"], gate_res)
        self.assertEqual(gate_res["action"], "publish")
        self.assertTrue(publish_file.exists())
        self.assertTrue(state_path.exists())

        # 5. Close phase
        close_res = close_phase(
            phase=1,
            spine="BIBLE",
            locks=parsed["locks"],
            tokens_in="1250",
            tokens_out="3400",
        )
        self.assertTrue(close_res["success"], close_res)
        self.assertEqual(close_res["next_phase"], 2)

        # 6. Verify state advanced to phase 1
        state_data = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state_data["current_phase"], 1)

        # 7. Perform rollback back to phase 0
        rollback_res = rollback(self.root, target_phase=0, reason="Alpha test rollback")
        self.assertTrue(rollback_res["success"], rollback_res)
        self.assertEqual(rollback_res["target_phase"], 0)

        # Verify state updated to phase 0
        state_data_after = json.loads(state_path.read_text(encoding="utf-8"))
        self.assertEqual(state_data_after["current_phase"], 0)
        self.assertEqual(state_data_after["history"][-1]["event"], "ROLLBACK")


if __name__ == "__main__":
    unittest.main()
