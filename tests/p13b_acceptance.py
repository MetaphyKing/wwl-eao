import os
import shutil
from p13b_prime import (
    Journal, Prime, 
    TaskIdRejected, E_ID_MALFORMED,
    validate_task_id
)

def run_acceptance_proofs():
    root = os.path.abspath("test_journal_root")
    if os.path.exists(root):
        shutil.rmtree(root)
    
    j = Journal(root)
    j.initialize_budget("test-run", 10, epoch=1)
    p = Prime("P0")
    
    print("==================================================")
    print(" ACCEPTANCE PROOF 1: REFUSAL SUITE")
    print("==================================================")
    
    # Attack 1: Charset Whitelist
    try:
        validate_task_id("P0-00001-!@#$")
        print("[FAIL] Kernel accepted a non-ASCII/invalid character in task_id.")
    except E_ID_MALFORMED as e:
        print(f"[PASS] Kernel refused invalid charset: {e}")

    # Attack 2: Case Variant Collision
    tid_upper = "P0-000001-DEADBEEF"
    tid_lower = tid_upper.lower()
    
    # Bypass Prime issue so we can force the exact strings
    try:
        j.intent_with_budget(tid_upper, "test-run", 1, b"payload", prime=None)
        print(f"[INFO] Inserted canonical ID: {tid_upper}")
        
        # Attack with the lowercase variant
        j.intent_with_budget(tid_lower, "test-run", 1, b"payload", prime=None)
        print("[FAIL] Kernel accepted case-variant collision. COLLATE NOCASE is broken.")
    except TaskIdRejected as e:
        print(f"[PASS] Kernel correctly refused case-variant via UNIQUE constraint: {e}")

    print("\n==================================================")
    print(" ACCEPTANCE PROOF 4: CRASH-RESUME ORPHAN CATCH")
    print("==================================================")
    
    # Simulate a run with 3 tasks
    tid_clean = p.issue()
    tid_orphan = p.issue()
    
    # Task 1: Clean (Intent -> Terminal)
    j.intent_with_budget(tid_clean, "test-run", 1, b"", p)
    j.terminal(tid_clean, b"SUCCESS", p)
    
    # Task 2: Orphan (Intent -> [CRASH])
    j.intent_with_budget(tid_orphan, "test-run", 1, b"", p)
    print(f"[INFO] Task {tid_orphan} intent recorded. Simulating crash before terminal...")
    
    # Reconcile
    diff = j.reconcile(dispatched=[tid_clean, tid_orphan])
    
    if tid_orphan in diff["intent_without_terminal"]:
        print(f"[PASS] Reconcile successfully caught the orphan task in missing-list.")
    else:
        print("[FAIL] Reconcile missed the orphan task.")
        
    if tid_clean not in diff["intent_without_terminal"]:
        print("[PASS] Reconcile correctly ignored the completed task.")
    else:
        print("[FAIL] Reconcile flagged a completed task as missing.")

if __name__ == "__main__":
    run_acceptance_proofs()
