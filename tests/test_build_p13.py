"""Unit tests for Phase 13 build components: AntiLazyASTChecker and Rollback."""

import json
import tempfile
import unittest
from pathlib import Path

from engine.ast_checker import check_code_for_lazy_stubs
from wwl_phase.rollback import rollback


class Phase13BuildTests(unittest.TestCase):
    def test_ast_checker_detects_pass_stub(self):
        code = """
def foo():
    pass
"""
        defects = check_code_for_lazy_stubs(code)
        self.assertEqual(len(defects), 1)
        self.assertIn("pass stub", defects[0].lower())

    def test_ast_checker_detects_docstring_only(self):
        code = """
def bar():
    \"\"\"This is a docstring with no implementation.\"\"\"
"""
        defects = check_code_for_lazy_stubs(code)
        self.assertEqual(len(defects), 1)
        self.assertIn("empty", defects[0].lower())

    def test_ast_checker_passes_real_implementation(self):
        code = """
def calculate(a, b):
    \"\"\"Calculates sum.\"\"\"
    result = a + b
    return result
"""
        defects = check_code_for_lazy_stubs(code)
        self.assertEqual(len(defects), 0)

    def test_rollback_reverts_state_safely(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_file = root / "wwl_state.json"
            state_data = {
                "version": "1.1.0",
                "active_spine": "BIBLE",
                "current_phase": 5,
                "history": []
            }
            state_file.write_text(json.dumps(state_data), encoding="utf-8")

            res = rollback(root, target_phase=2, reason="Test rollback")
            self.assertTrue(res["success"])
            self.assertEqual(res["target_phase"], 2)

            updated = json.loads(state_file.read_text(encoding="utf-8"))
            self.assertEqual(updated["current_phase"], 2)
            self.assertEqual(len(updated["history"]), 1)
            self.assertEqual(updated["history"][0]["event"], "ROLLBACK")


if __name__ == "__main__":
    unittest.main()
