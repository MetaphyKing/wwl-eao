# ML-COMPILED-REPORT
## 0. STATUS & BNS FOR PRIME
- **Spine:** BIBLE
- **Phase:** 06 (BRAINSTORM)
- **Slug:** brainstorm
- **Artifact:** WWL-BIBLE-P06-brainstorm.md
- **Status:** Complete / Verified

---

# WWL-BIBLE-P06: Concrete Implementation Approaches (BRAINSTORM)

## 1. Executive Summary

Phase 06 (`BRAINSTORM`) generates and evaluates multiple concrete technical architectures under the path locked in Phase 05: **Embedded-First Core with Pluggable Bus Hooks**. 

Having rejected reliance on external resident daemons or network infrastructure, the design challenge shifts to engineering a robust, zero-dependency, modular Python runtime that guarantees fail-closed execution, sub-second gating latency, and deterministic state transitions.

This document details three distinct architectural approaches, subjects them to a comparative trade-off matrix, and selects the optimal foundation for formal system design in Phase 07 (`DESIGN`).

---

## 2. Exploration of Implementation Approaches

```mermaid
graph TD
    subgraph Approach 1: Monolithic Script
        M1[CLI Entrypoint] --> M2[Monolithic Script Logic]
        M2 --> M3[(Direct SQLite & FS Mutations)]
    end

    subgraph Approach 2: Pure Functional Transformation
        F1[CLI Inputs] --> F2[State + Draft Context]
        F2 --> F3[Pure Functional Evaluation Chain]
        F3 --> F4[Effect Interpreter: FS + SQLite Commit]
    end

    subgraph Approach 3: Layered Kernel with Middleware Pipeline
        L1[CLI & Library Ingress] --> L2[Canal-Lock State Machine]
        L2 --> L3[Composable Verification Pipeline]
        L3 --> L3A[Pass 1: Security & Density]
        L3 --> L3B[Pass 1.2: Anti-Lazy Regex]
        L3 --> L3C[Pass 1.5: AST Syntax]
        L3 --> L3D[Pass 2: WAL Journal Reconcile]
        L3 --> L4[Atomic Storage Engine]
        L4 --> L5[Pluggable Egress Bus Notifier]
    end
```

---

### 2.1 Approach 1: Monolithic Script Architecture ("The Rapid CLI")

#### Architectural Description
All canal-lock functionality is collapsed into a single, tightly coupled procedural script (`wwl_engine.py`). State verification, file checks, regex scanning, SQLite operations, and JSON file updates occur within sequential procedural blocks inside the CLI dispatch function.

#### Technical Strengths
- Minimal file count and zero internal import overhead.
- Simple, linear code flow that is easy to read from top to bottom.
- Sub-10ms startup latency.

#### Critical Liabilities
- **Brittle Testability:** Unit testing individual verification filters requires executing the full command line or complex mocking of disk state.
- **High Maintenance Friction:** Adding new verification passes (such as AST parsing or rollback logging) bloats the single file and increases regression risks.
- **Tight Coupling:** Storage, business logic, and terminal presentation are inextricably linked.

---

### 2.2 Approach 2: Pure Functional State Machine ("Transformational Engine")

#### Architectural Description
The engine is structured as a pure mathematical state machine. State is represented as immutable data classes (`FrozenState`, `DraftContext`). The gating verification process is an immutable sequence of pure predicates:
```
verify :: (DraftContext, FrozenState) -> Result[DraftContext, VerificationError]
```
Filesystem reads, SQLite transactions, and artifact publications are handled exclusively by an external IO interpreter at the outermost boundary of the process.

#### Technical Strengths
- Complete mathematical determinism with zero hidden side-effects.
- 100% reproducible property-based unit testing using in-memory mock contexts.
- Flawless rollback semantics: because states are immutable snapshots, a rollback simply points to a previous state record.

#### Critical Liabilities
- High cognitive overhead and verbose boilerplate for simple filesystem operations.
- Awkward integration with SQLite WAL, which is inherently stateful and connection-bound.
- Over-engineering for a pragmatic agentic developer CLI.

---

### 2.3 Approach 3: Layered Modular Kernel with Middleware Pipeline ("The Industrial Standard")

#### Architectural Description
Adopt a clean-architecture pattern comprising five decoupled subsystems:
1. **Canal-Lock Lifecycle Manager (`wwl_phase/`):**
   - Implements the monotonic state machine (`bind`, `gate`, `close`, `rollback`).
   - Translates inbound agent prompts into structured operational contexts.
2. **Composable Verification Pipeline (`engine/pipeline/`):**
   - Executes validation passes sequentially through a middleware chain:
     - `PathSecurityMiddleware`: Prevents path traversal and verifies directory boundaries.
     - `ContentDensityMiddleware`: Rejects files below 100 bytes.
     - `AntiLazyRegexMiddleware`: Precompiled flat alternation scan for unfinished code markers.
     - `ASTSyntaxPreflightMiddleware`: Python AST introspection catching empty stubs and syntax errors.
     - `JournalReconciliationMiddleware`: Verifies consistency against SQLite WAL transactions.
3. **Atomic Storage Engine (`engine/storage/`):**
   - Manages dual-layer persistence: ACID transactions in SQLite (`eao.journal.sqlite3`) and atomic file replacement for state cards (`wwl_state.json`) and artifacts (`Bible/`, `Build/`).
4. **Pluggable Egress Bus Notifier (`engine/notify/`):**
   - Provides non-blocking, fire-and-forget hooks for external messaging buses (e.g., writing to IFCH outbox or HTTP webhooks).
5. **Presentation & CLI Layer (`wwl_phase/__main__.py`):**
   - CLI interface emitting standardized JSON contracts (`{"success": bool, "action": str, ...}`).

---

## 3. Comparative Evaluation Matrix

| Criterion | Weight | Approach 1 (Monolithic) | Approach 2 (Pure Functional) | Approach 3 (Layered Middleware) |
| :--- | :--- | :--- | :--- | :--- |
| **Separation of Concerns** | 20% | 4/10 | 9/10 | **10/10** |
| **Isolated Unit Testability** | 20% | 5/10 | 10/10 | **9/10** |
| **Extensibility (New Passes/Spines)** | 20% | 4/10 | 7/10 | **10/10** |
| **Pragmatic Implementation Complexity** | 15% | 9/10 | 4/10 | **8/10** |
| **Fault Isolation & Error Classification** | 15% | 5/10 | 9/10 | **10/10** |
| **Performance (<50ms Execution)** | 10% | 10/10 | 7/10 | **9/10** |
| **Weighted Composite Score** | 100% | **5.75 / 10** | **7.90 / 10** | **9.40 / 10** |

---

## 4. The Selected Architecture

We select **Approach 3: Layered Modular Kernel with Middleware Pipeline** as the unified foundation for WWL-EAO.

### Key Architectural Rationale
1. **Uncoupled Verification Filters:** Each gate check lives in an isolated, independently testable component. Adding the Python AST validator or new language linters requires adding a single filter to the pipeline without touching the SQLite engine or CLI parser.
2. **Deterministic Error Mapping:** Middleware filters raise distinct typed exceptions that `classify.py` maps unambiguously to actions (`publish`, `rewrite`, `split`, `stop`).
3. **Safe Extensibility:** Supports both existing spines (`BIBLE`, `BUILD`) and future spines (`MICRO`) without structural rewrites.

---

## 5. Verification & Acceptance Checklist

- [x] Phase 06 Restatement: Concrete implementation approaches evaluated (BRAINSTORM).
- [x] Three diverse architectural approaches defined and modeled.
- [x] Comprehensive 6-axis weighted evaluation matrix completed.
- [x] Approach 3 (Layered Modular Kernel with Middleware Pipeline) decisively selected.
- [x] Zero lazy placeholder patterns present.
- [x] Ready for gate execution and atomic publication to `Bible/WWL-BIBLE-P06-brainstorm.md`.
