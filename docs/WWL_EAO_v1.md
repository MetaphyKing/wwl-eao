# WWL-EAO v1.0 Architecture & Operational Specification

## 1. Executive Summary

**WWL-EAO** is the synthesis of **Work Work Loop (WWL)** and **Every Agent Orchestrator (EAO)** into a singular, high-integrity autonomous execution framework.

Modern large language models and multi-agent systems suffer from common failure modes:
1. **Premature Multi-Phase Leaps:** Agents attempt to design, build, test, and declare a project complete in a single turn, producing shallow, untested, or hallucinated implementations.
2. **Lazy Code Stubs:** Models emit comments such as `// TODO: Implement later` or `# rest of code goes here` rather than generating complete, working software.
3. **State Corruption & Drift:** Uncoordinated state updates lead to desynchronization between what the agent claims to have built and what actually exists on disk.
4. **Context Collapse:** As token bloat escalates, models lose coherence and forget constraints established in earlier stages.

WWL-EAO resolves these systemic issues through **Canal-Lock Phased Execution** backed by a **Fail-Closed SQLite WAL Gating Engine**.

---

## 2. The Canal-Lock Lifecycle

The canal-lock model enforces that work proceeds strictly one phase at a time. An agent cannot proceed to Phase `N+1` until Phase `N` has been verified, gated, published, and acknowledged.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CLI as wwl_phase CLI
    participant Engine as EAO Hybrid Gate Engine
    participant Disk as Filesystem & SQLite WAL
    participant Agent as Autonomous Agent

    User->>Agent: Send Start Prompt (or "continue")
    Agent->>CLI: bind phase N
    Agent->>Disk: Private Work (Create Code & Test files)
    Agent->>Disk: Write draft phase artifact to drafts/
    Agent->>Engine: Run gate --phase N --draft ...
    Engine->>Engine: Pass 1: Anti-lazy regex & file density checks
    Engine->>Engine: Pass 1.5: AST syntax compilation checks
    Engine->>Disk: SQLite WAL Journal reconciliation
    Engine-->>Agent: Gate Approved (or Diagnostic Refusal)
    Agent->>CLI: close phase N
    Agent-->>User: Chat Delivery + Exact Gate Line + BNP
    Note over Agent,User: Agent stops and waits for User "continue"
```

---

## 3. Dual Spines

### 3.1 SPINE BIBLE (Phases 01–20)
Focuses on deep conceptualization, threat modeling, hostile auditing, and formal architecture proofs before code generation:
- **01 IDEA:** Verbose, complete summary of parts, functions, features, abilities, and capabilities.
- **02 BREAK_OLD:** Hostile audit of existing competing or predecessor solutions.
- **03 BREAK_NEW:** Hostile attack on the newly proposed solution at its best.
- **04 RESEARCH_HUNT:** Literature, API, and architectural research.
- **05 SHOULDER_ANGELS:** Explicit safe vs. bold architectural fork; locks a single path.
- **06 BRAINSTORM:** Approach generation within the locked path.
- **07 DESIGN:** Deep interface, schema, and component layout.
- **08 IMPROVE:** Systematic tightening against break results; initial optimizations.
- **09 PLAN:** Ordered build sequence, dependency graph, and critical risks.
- **10 SHOULDER_ANGELS:** Second fork on execution tactics and implementation trade-offs.
- **11 HUNDRED_GUARANTEE:** 100% Guaranteed Proof checklist: artifact inventory, verification methods, rollback guarantees.
- **12 SPEC:** Full, implementation-ready formal specification.
- **13 BUILD:** Architectural prototypes and foundational code files on disk.
- **14 TEST:** Automated test harnesses and verification matrices on disk.
- **15 BUG_HUNT:** Defect identification, debugging, and code fixes.
- **16 BREAK:** Hostile stress-testing and fault injection.
- **17 OPTIMIZE:** Measurable speed, token, memory, and complexity optimizations.
- **18 ALPHA:** Initial verified shippable codebase.
- **19 BETA:** Hardened release candidate with zero open test failures.
- **20 PRODUCTION_V1:** Locked production baseline and system handoff.

### 3.2 SPINE BUILD (Phases 21–30)
Operational production engineering and deployment lifecycle (entered only after Phase 20 is published):
- **21 INVENTORY:** Map baseline files against implementation requirements.
- **22 ENGINE:** Core runtime engine files on disk.
- **23 INTERFACE:** APIs, CLIs, and client interfaces on disk.
- **24 SURFACES:** Integrations, webhooks, and third-party surfaces.
- **25 TESTS:** Comprehensive integration, regression, and unit test suites.
- **26 VERIFY:** Live runtime verification and execution trace confirmation.
- **27 BUG_HUNT_LIVE:** Live defect capture and in-stride hotfixes.
- **28 BREAK_HOSTILE:** Penetration and stress testing of live services.
- **29 OPTIMIZE:** Resource profiling, latency trimming, and token reduction.
- **30 PRODUCTION_PATCH:** Final verified patch, diff ledger, and rollback plan.

---

## 4. Gating Architecture: Dual-Pass Fail-Closed

The gating engine (`engine/hybrid_gate_harness.py`) evaluates drafts before they can be promoted to durable storage:

1. **Pass 1: Programmatic & Structural Verification:**
   - **Path Traversal Defense:** Confirms all targeted files reside inside workspace roots.
   - **File Existence & Content Density:** Rejects drafts under 100 bytes or empty files.
   - **Anti-Lazy Regex Scanner:** Scans every line using a single precompiled flat regex alternation for prohibited patterns:
     - `(?i)#\s*TODO`
     - `(?i)//\s*TODO`
     - `(?i)<!--\s*TODO\s*-->`
     - `(?i)#\s*rest\s+of\s+code`
     - `(?i)\[insert\s+code\s+here\]`
   - **Token-Bloat Defense:** Enforces structured report headers (`# ML-COMPILED-REPORT`, `WWL-`, `# Work Work Loop`).
2. **Pass 1.5: Preflight Syntactic Check:**
   - Pre-compiles all modified or generated Python scripts using `py_compile` to catch syntax errors immediately.
3. **SQLite WAL Journal Reconciliation:**
   - Ensures that recorded tasks, stay IDs, and artifact paths match the journal database without discrepancy.

---

## 5. Standard Rules of Engagement

1. Complete all required artifacts for each phase (all code files + the phase artifact).
2. Fix all errors and defects at the appropriate times during the run.
3. Apply all updates and optimizations in-stride.
4. Conclude phase deliveries with the exact gate sentence:
   `Phase N of Y. Prompt continue to proceed to the next phase.`
5. Output the fenced `BEGIN_WWL ... END_WWL` tokenized Best Next Prompt block and stop.
