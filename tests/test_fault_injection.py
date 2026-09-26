"""Hostile fault injection and adversarial stress tests for WWL-EAO."""

import json
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from engine.hybrid_gate_harness import WWLGatingHarness, WWLHarnessError
from wwl_phase.rollback import rollback
from wwl_phase.bind import bind


class TestFaultInjection(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_fault_")
        self.root = Path(self.tmp)
        os.environ["WWL_ROOT"] = str(self.root)

    def tearDown(self):
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_directory_traversal_exploit_rejected(self):
        """Verify gating harness rejects path traversal targeting locations outside root."""
        harness = WWLGatingHarness()
        traversal_path = str(self.root.parent / "unauthorized_file.txt")

        with self.assertRaises(WWLHarnessError) as ctx:
            harness.run_pass_1_programmatic(traversal_path, target_phase_num=1)

        self.assertIn("Security Violation", str(ctx.exception))
        if hasattr(harness, "journal") and harness.journal:
            harness.journal.close()

    def test_corrupted_state_json_handled_cleanly(self):
        """Verify rollback and bind fail gracefully when wwl_state.json contains truncated corrupt bytes."""
        state_file = self.root / "wwl_state.json"
        state_file.write_bytes(b'{"current_phase": 10, "broken": ')  # Truncated JSON

        # Test rollback behavior
        res_rollback = rollback(self.root, target_phase=5, reason="Test corrupt state")
        self.assertFalse(res_rollback["success"])
        self.assertIn("Failed to read wwl_state.json", res_rollback["error"])

        # Test bind behavior
        res_bind = bind(self.root, action="continue")
        self.assertFalse(res_bind["success"])
        self.assertIn("not valid json", res_bind["error"].lower())

    def test_corrupted_sqlite_header_detected(self):
        """Verify SQLite database header corruption is detected cleanly."""
        db_path = self.root / "eao.journal.sqlite3"
        db_path.write_bytes(b"NOT A SQLITE DATABASE CORRUPT HEADER DATA 0123456789")

        # Attempting SQLite connection with a query on corrupted file should raise DatabaseError
        with self.assertRaises(sqlite3.DatabaseError):
            conn = sqlite3.connect(str(db_path), timeout=5)
            try:
                conn.execute("SELECT * FROM sqlite_master").fetchall()
            finally:
                conn.close()

    def test_binary_garbage_passed_to_ast_preflight(self):
        """Verify passing raw binary file with non-utf8 bytes to AST preflight fails cleanly."""
        harness = WWLGatingHarness()
        bin_file = self.root / "garbage.py"
        bin_file.write_bytes(b"\x80\x03\x04\xff\xfe\x00\x00\xaa\xbb\xcc")

        with self.assertRaises(WWLHarnessError) as ctx:
            harness.run_pass_1_5_preflight(str(bin_file))

        err_msg = str(ctx.exception).lower()
        self.assertTrue("syntax" in err_msg or "compile failure" in err_msg or "codec" in err_msg or "error" in err_msg)
        if hasattr(harness, "journal") and harness.journal:
            harness.journal.close()


if __name__ == "__main__":
    unittest.main()
