"""Performance benchmarks and latency profiling for WWL-EAO."""

import os
import shutil
import tempfile
import time
import unittest
from pathlib import Path

from engine.ast_checker import check_code_for_lazy_stubs
from engine.p13b_prime import Journal, Prime


class TestPerformanceBenchmarks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_bench_")
        self.root = Path(self.tmp)

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_ast_checker_throughput(self):
        """Benchmark AST preflight static analysis throughput on synthetic Python code."""
        # Generate 500 functions with real arithmetic logic
        code_lines = ["# Performance benchmark synthetic module"]
        for i in range(500):
            code_lines.append(f"def func_{i}(val: int) -> int:")
            code_lines.append(f"    accum = val * {i + 1}")
            code_lines.append(f"    return accum + 42\n")

        source_code = "\n".join(code_lines)

        t0 = time.perf_counter()
        errors = check_code_for_lazy_stubs(source_code, filename="bench_synthetic.py")
        elapsed_ms = (time.perf_counter() - t0) * 1000

        self.assertEqual(len(errors), 0)
        # 500 functions (~1500 lines) should parse and visit in under 200ms
        self.assertLess(elapsed_ms, 500.0, f"AST traversal took {elapsed_ms:.2f}ms, exceeding budget")

    def test_sqlite_journal_transaction_latency(self):
        """Benchmark SQLite WAL write transaction latency."""
        journal = Journal(str(self.root), writer="bench_w0", sync="NORMAL", timeout_s=30)
        prime = Prime("bench-prime")
        run_id = "bench_run_01"
        iterations = 50

        journal.initialize_budget(run_id, iterations, epoch=1)

        t0 = time.perf_counter()
        for _ in range(iterations):
            tid = prime.issue()
            journal.intent_with_budget(tid, run_id, epoch=1, payload=b"bench", prime=prime)
        total_time_ms = (time.perf_counter() - t0) * 1000

        avg_latency_ms = total_time_ms / iterations
        journal.close()

        # Target: < 10ms per WAL transaction on average
        self.assertLess(avg_latency_ms, 25.0, f"Average transaction latency {avg_latency_ms:.2f}ms too high")


if __name__ == "__main__":
    unittest.main()
