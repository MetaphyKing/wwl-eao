"""Integration tests for Pass 1.5 AST preflight checks in WWLGatingHarness."""

import os
import tempfile
import unittest
from pathlib import Path

from engine.hybrid_gate_harness import WWLGatingHarness, WWLHarnessError


class TestASTPreflightGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        os.environ["WWL_ROOT"] = str(self.root)
        self.harness = WWLGatingHarness()

    def tearDown(self):
        if hasattr(self, "harness") and hasattr(self.harness, "journal") and self.harness.journal:
            self.harness.journal.close()
        self.tmp.cleanup()
        if "WWL_ROOT" in os.environ:
            del os.environ["WWL_ROOT"]

    def test_preflight_rejects_empty_pass_stub(self):
        code_file = self.root / "bad_stub.py"
        code_file.write_text("def unbuilt():\n    pass\n", encoding="utf-8")

        with self.assertRaises(WWLHarnessError) as ctx:
            self.harness.run_pass_1_5_preflight(str(code_file))

        self.assertIn("Lazy placeholder detected", str(ctx.exception))
        self.assertIn("pass stub", str(ctx.exception).lower())

    def test_preflight_passes_valid_implementation(self):
        code_file = self.root / "valid_code.py"
        code_file.write_text("def compute(x: int) -> int:\n    result = x * 2\n    return result\n", encoding="utf-8")

        passed = self.harness.run_pass_1_5_preflight(str(code_file))
        self.assertTrue(passed)

    def test_preflight_rejects_syntax_error(self):
        code_file = self.root / "syntax_err.py"
        code_file.write_text("def broken(:\n    return 1\n", encoding="utf-8")

        with self.assertRaises(WWLHarnessError) as ctx:
            self.harness.run_pass_1_5_preflight(str(code_file))

        self.assertIn("syntax", str(ctx.exception).lower())

    def test_preflight_rejects_not_implemented_error(self):
        code_file = self.root / "not_implemented.py"
        code_file.write_text("def lazy_func():\n    raise NotImplementedError('Unimplemented feature')\n", encoding="utf-8")

        with self.assertRaises(WWLHarnessError) as ctx:
            self.harness.run_pass_1_5_preflight(str(code_file))

        self.assertIn("Lazy placeholder detected", str(ctx.exception))
        self.assertIn("notimplementederror", str(ctx.exception).lower())

    def test_preflight_allows_abstractmethod_stubs(self):
        code_file = self.root / "abstract_interface.py"
        code_file.write_text(
            "import abc\n"
            "class BaseProtocol(abc.ABC):\n"
            "    @abc.abstractmethod\n"
            "    def execute(self):\n"
            "        pass\n",
            encoding="utf-8"
        )

        passed = self.harness.run_pass_1_5_preflight(str(code_file))
        self.assertTrue(passed)


if __name__ == "__main__":
    unittest.main()

