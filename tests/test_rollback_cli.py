"""End-to-end integration tests for the wwl_phase rollback CLI command."""

import json
import tempfile
import unittest
from pathlib import Path

from wwl_phase.__main__ import main


class TestRollbackCLI(unittest.TestCase):
    def test_rollback_cli_happy_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_file = root / "wwl_state.json"
            run_card = root / "wwl_run.json"

            state_data = {
                "version": "1.1.0",
                "active_spine": "BIBLE",
                "current_phase": 8,
                "history": []
            }
            state_file.write_text(json.dumps(state_data), encoding="utf-8")
            run_card.write_text(json.dumps({"phase": 9, "current_phase": 8}), encoding="utf-8")

            # Execute CLI rollback to phase 4
            exit_code = main(["rollback", "--root", str(root), "--target-phase", "4", "--reason", "Architecture pivot"])
            self.assertEqual(exit_code, 0)

            # Assert state updated
            updated_state = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(updated_state["current_phase"], 4)
            self.assertEqual(len(updated_state["history"]), 1)
            self.assertEqual(updated_state["history"][0]["reason"], "Architecture pivot")

            # Assert run card updated
            updated_card = json.loads(run_card.read_text(encoding="utf-8"))
            self.assertEqual(updated_card["current_phase"], 4)
            self.assertEqual(updated_card["phase"], 5)

    def test_rollback_rejects_forward_phase(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_file = root / "wwl_state.json"
            state_data = {"version": "1.1.0", "active_spine": "BIBLE", "current_phase": 4, "history": []}
            state_file.write_text(json.dumps(state_data), encoding="utf-8")

            # Attempt forward rollback
            exit_code = main(["rollback", "--root", str(root), "--target-phase", "6"])
            self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main()
