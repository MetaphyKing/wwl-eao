# EAO Kernel Core Architecture

This directory houses the core dispatch and state reconciliation primitives for the **Every Agent Orchestrator (EAO)** integration within **WWL-EAO**.

---

## Architecture Overview

```mermaid
graph TD
    A[Inbound Agent Prompt] --> B[wwl_phase bind]
    B --> C[Private Work Execution]
    C --> D[Code Creation on Disk]
    C --> E[Draft Phase Artifact]
    D --> F[engine/hybrid_gate_harness.py]
    E --> F
    F --> G{Pass 1 Gating}
    G -- Fail --> H[classify.py / In-Stride Fix]
    H --> C
    G -- Pass --> I{SQLite WAL Journal Reconcile}
    I -- Mismatch --> J[EAOGateRefusal]
    I -- Verified --> K[Atomic Publication]
    K --> L[wwl_phase close]
    L --> M[Phase Delivery + BNP]
```

---

## Key Components

1. **SQLite WAL State Persistence (`engine/eao_kernel_loop.py`):**
   - Eliminates file race conditions and state corruption across asynchronous agent calls.
   - Enforces atomic state transitions between phases.

2. **Predicate Evaluation (`engine/predicates.py`):**
   - Fail-closed Boolean evaluation.
   - Requires verification of all generated files, ledger records, and task stays prior to gate clearance.

3. **Retrospective Broker (`engine/retrospective_broker.py`):**
   - Monitors execution failures.
   - If an agent hits repeated execution failures (configured threshold: 3), automatically triggers a programmatic subphase split (`[Na, Nb]`) to prevent context window collapse.

4. **Zero Placeholder Defense:**
   - Pre-compiled O(1) flat regex alternation scanning all drafted text and code files for lazy development markers (`# TODO`, `// TODO`, `[insert code here]`, `# rest of code`).
