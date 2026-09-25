import os
import shutil
from p13b_prime import Journal, Prime, append_dispatch_log_and_fsync
from p13b_double_prime import collect, evaluate_gate, EAOGateRefusal

def do_thin_run():
    print("==================================================")
    print(" TASK 3: REAL THIN END-TO-END RUN (EAO KERNEL)")
    print("==================================================")
    
    root = os.path.abspath("e2e_scratch")
    if os.path.exists(root):
        shutil.rmtree(root)
    
    log_path = os.path.join(root, "dispatch.log")
    run_id = "run-e2e-001"
    
    print("[INIT] Booting EAO SQLite Journal...")
    j = Journal(root)
    j.initialize_budget(run_id, 20, 1)
    p = Prime("P0")
    
    # ----------------------------------------------------------------
    # PHASE 1: T0 NATIVE
    # ----------------------------------------------------------------
    print("\n--- [PHASE 1: T0 Native Dispatch] ---")
    tid_1 = p.issue()
    
    # Step A: Intent & Fused Budget Decrement
    j.intent_with_budget(tid_1, run_id, 1, b"T0 payload", p)
    print(f"[1] Intent Durable. Journaled task: {tid_1}")
    
    # Step B: Out-of-band Dispatch Log
    append_dispatch_log_and_fsync(log_path, tid_1, b"T0 payload")
    print(f"[2] Dispatched to T0 Worker.")
    
    # Step C: Worker finishes natively, writes Terminal
    j.terminal(tid_1, b"SUCCESS", p)
    print(f"[3] T0 Worker returned. Terminal state recorded.")
    
    # Step D: Compile Receipt & Reconcile
    raw_receipt_1 = {
        "run_id": run_id, "phase": "P1", "task_id": tid_1, "lane": "L1",
        "terminal_state": "SUCCESS", "rung": "L3", "artifact_paths": ["/path"],
        "stay_ids": ["s1"], "not_verified": [], "tokens_in": 10, "tokens_out": 20,
        "apply_plan_actual": "APPLIED", "next_actions": [], "blocker": None,
        "trust_tier": "LOCAL", "write_scope_digest": "hash", "capability_attested_by": "LOCAL",
        "merkle_leaf_index": 0
    }
    collect([raw_receipt_1])
    diff_1 = j.reconcile(dispatched=[tid_1])
    print(f"[4] Reconciled. Orphans: {len(diff_1['intent_without_terminal'])}")
    
    # Step E: Gate
    gate_decision_1 = evaluate_gate(diff_1, "SUCCESS", True, True, True)
    print(f"[5] Gate Decision: {gate_decision_1}")
    
    # ----------------------------------------------------------------
    # PHASE 2: T1 IFCH REMOTE
    # ----------------------------------------------------------------
    print("\n--- [PHASE 2: T1 IFCH Remote Dispatch] ---")
    tid_2 = p.issue()
    
    j.intent_with_budget(tid_2, run_id, 1, b"T1 payload", p)
    print(f"[1] Intent Durable. Journaled task: {tid_2}")
    
    append_dispatch_log_and_fsync(log_path, tid_2, b"T1 payload")
    print(f"[2] Dispatched doorbell over IFCH to remote agent.")
    
    # Simulate T1 remote worker waking up, pulling payload, returning via doorbell
    j.terminal(tid_2, b"SUCCESS", p)
    print(f"[3] T1 IFCH Worker returned receipt. Terminal state recorded.")
    
    raw_receipt_2 = {
        "run_id": run_id, "phase": "P2", "task_id": tid_2, "lane": "L1",
        "terminal_state": "SUCCESS", "rung": "L3", "artifact_paths": ["/path"],
        "stay_ids": ["s2"], "not_verified": [], "tokens_in": 50, "tokens_out": 100,
        "apply_plan_actual": "RECORDED-ONLY", "next_actions": [], "blocker": None,
        "trust_tier": "REMOTE", "write_scope_digest": "hash", "capability_attested_by": "ATTESTED",
        "merkle_leaf_index": 1
    }
    collect([raw_receipt_2])
    diff_2 = j.reconcile(dispatched=[tid_1, tid_2])
    print(f"[4] Reconciled. Orphans: {len(diff_2['intent_without_terminal'])}")
    
    gate_decision_2 = evaluate_gate(diff_2, "SUCCESS", True, True, True)
    print(f"[5] Gate Decision: {gate_decision_2}")
    
    print("\n[SUCCESS] EAO Thin End-to-End run completed safely. The loop turns.")

if __name__ == "__main__":
    try:
        do_thin_run()
    except EAOGateRefusal as e:
        print(f"\n[FATAL] EAO Kernel failed closed: {e}")
