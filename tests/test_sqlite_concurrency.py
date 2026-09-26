"""Concurrency and lock contention integration test for Journal and Gating."""

import os
import shutil
import tempfile
import threading
import unittest
from pathlib import Path

from engine.p13b_prime import Journal, Prime, BudgetExhausted


class TestSQLiteConcurrency(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wwl_concur_")
        self.root = Path(self.tmp)
        self.prime = Prime("prime-root")

    def tearDown(self):
        try:
            shutil.rmtree(self.tmp, ignore_errors=True)
        except Exception:
            pass

    def test_multi_threaded_budget_decrement(self):
        """Verify multiple threads concurrently decrementing budget under WAL mode with separate connections."""
        init_journal = Journal(str(self.root), writer="primary", sync="NORMAL", timeout_s=30)
        run_id = "test_run_concur"
        total_budget = 50
        epoch = 1
        init_journal.initialize_budget(run_id, total_budget, epoch)
        init_journal.close()

        thread_count = 5
        decrements_per_thread = 10
        errors = []

        def worker(w_id: int):
            worker_journal = Journal(str(self.root), writer=f"w{w_id}", sync="NORMAL", timeout_s=30)
            try:
                for _ in range(decrements_per_thread):
                    task_id = self.prime.issue()
                    worker_journal.intent_with_budget(task_id, run_id, epoch, payload=b"worker", prime=self.prime)
            except Exception as exc:
                errors.append(exc)
            finally:
                worker_journal.close()

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(thread_count)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Check remaining budget with verification connection
        verify_journal = Journal(str(self.root), writer="verifier", sync="NORMAL", timeout_s=30)
        row = verify_journal.db.execute("SELECT remaining FROM budget WHERE run_id=?", (run_id,)).fetchone()
        verify_journal.close()

        self.assertEqual(len(errors), 0, f"Encountered concurrency errors: {errors}")
        self.assertIsNotNone(row)
        self.assertEqual(row[0], 0, f"Expected 0 remaining, got {row[0]}")

    def test_budget_exhaustion_under_concurrency(self):
        """Verify thread-safe handling when budget runs out during concurrent requests."""
        init_journal = Journal(str(self.root), writer="primary2", sync="NORMAL", timeout_s=30)
        run_id = "test_run_exhaust"
        total_budget = 5
        epoch = 1
        init_journal.initialize_budget(run_id, total_budget, epoch)
        init_journal.close()

        thread_count = 10
        exhaustion_counts = []
        success_counts = []
        lock = threading.Lock()

        def worker(w_id: int):
            worker_journal = Journal(str(self.root), writer=f"ex_w{w_id}", sync="NORMAL", timeout_s=30)
            task_id = self.prime.issue()
            try:
                worker_journal.intent_with_budget(task_id, run_id, epoch, payload=b"worker", prime=self.prime)
                with lock:
                    success_counts.append(task_id)
            except BudgetExhausted:
                with lock:
                    exhaustion_counts.append(task_id)
            except Exception as exc:
                self.fail(f"Unexpected exception under concurrency: {exc}")
            finally:
                worker_journal.close()

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(thread_count)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        verify_journal = Journal(str(self.root), writer="verifier2", sync="NORMAL", timeout_s=30)
        row = verify_journal.db.execute("SELECT remaining FROM budget WHERE run_id=?", (run_id,)).fetchone()
        verify_journal.close()

        self.assertEqual(row[0], 0)
        self.assertEqual(len(success_counts), 5)
        self.assertEqual(len(exhaustion_counts), 5)


if __name__ == "__main__":
    unittest.main()
