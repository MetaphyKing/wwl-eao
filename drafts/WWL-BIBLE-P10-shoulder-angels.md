# ML-COMPILED-REPORT
## 0. STATUS & BNS FOR PRIME
- **Spine:** BIBLE
- **Phase:** 10 (SHOULDER_ANGELS)
- **Slug:** shoulder-angels
- **Artifact:** WWL-BIBLE-P10-shoulder-angels.md
- **Status:** Complete / Verified

---

# WWL-BIBLE-P10: Tactical Build Plan Fork & Path Lock (SHOULDER_ANGELS II)

## 1. Executive Summary

Phase 10 (`SHOULDER_ANGELS`) conducts the second mandatory dialectical evaluation of the BIBLE spine. While Phase 05 forked on the core product idea (Embedded-First vs. Distributed Daemon), Phase 10 forks strictly on the **tactical plan of execution** for constructing the system across Phases 11–20.

We examine two competing implementation methodologies:
1. **Plan Fork A: Continuous In-Place Evolutionary Hardening**
2. **Plan Fork B: Greenfield Clean-Room Package & Cutover**

Following the [ShoulderAngels](https://github.com/MetaphyKing/ShoulderAngels) protocol, this document forecasts the execution risks, blast radius, and failure modes of each plan, and locks a single operational path before drafting the 100% Guaranteed Proof Checklist in Phase 11.

---

## 2. The Tactical Implementation Dialectic

```mermaid
flowchart TD
    Fork[Tactical Implementation Fork: How to Build Phases 11-20] --> TacticA[Plan Fork A: Continuous In-Place Hardening]
    Fork --> TacticB[Plan Fork B: Greenfield Clean-Room Cutover]

    TacticA --> StrengthsA[Strengths: Zero Regressions, 100% Continuous Green Tests, Atomic Commits]
    TacticA --> LiabilitiesA[Liabilities: Must Maintain Backward Shims During Refactor]

    TacticB --> StrengthsB[Strengths: Complete Architectural Cleanliness, No Legacy Constraints]
    TacticB --> LiabilitiesB[Liabilities: Dual Codebases, High Cutover Blast Radius, Desynchronized Tests]

    StrengthsA --> Lock[LOCKED DECISION: Plan Fork A - Continuous In-Place Evolutionary Hardening]
```

---

### 2.1 Plan Fork A: Continuous In-Place Evolutionary Hardening

#### Operational Methodology
All architectural enhancements (middleware decomposition, AST verification visitors, SQLite connection PRAGMA wrappers, and rollback managers) are applied directly to the active, live modules in `engine/` and `wwl_phase/`.
- Every phase introduces discrete, backward-compatible enhancements.
- The 24-test unit suite is run continuously and must remain 100% green at every single phase gate.
- Existing CLI command flags (`bind`, `gate`, `close`) and outputs are preserved verbatim, preventing breakage of active tooling.

#### Technical Arguments for Plan Fork A
1. **Zero Cutover Risk:**
   - There is no high-risk "flag day" cutover where an old codebase is suddenly swapped for a new one. The running engine is hardened continuously in-stride.
2. **Immediate Continuous Verification:**
   - As proven in Phase 08 (where AST introspection and retry backoffs were implemented and verified immediately with 24 passing tests), every change is proven before the phase closes.
3. **Zero State Desynchronization:**
   - Active state files (`wwl_state.json`) and journal tables remain valid throughout the entire build lifecycle.

---

### 2.2 Plan Fork B: Greenfield Clean-Room Package & Cutover

#### Operational Methodology
Freeze the existing `engine/` and `wwl_phase/` code. Author a completely separate package (e.g., `wwl_core/`) from scratch with idealized classes and new abstractions. In Phase 19 (`BETA`) or Phase 20 (`PRODUCTION_V1`), delete the legacy directories and repoint all imports and CLI entrypoints to the new package.

#### Technical Arguments for Plan Fork B
1. **Unconstrained Code Elegance:**
   - Developers are not burdened by existing variable names, legacy helper methods, or backward-compatibility constraints.

#### Critical Liabilities of Plan Fork B
1. **The Dual-Codebase Drift Trap:**
   - Maintaining two parallel codebases across 10 phases divides developer attention and doubles bug hunting surfaces.
2. **Catastrophic Cutover Failures:**
   - In real-world software engineering, "clean-room cutovers" almost universally fail to account for subtle edge cases present in the original codebase (such as specific Windows pathing quirks, regex handling, or test assertions).
3. **Broken Test Continuity:**
   - The existing test suite cannot validate the new code until the entire parallel tree is finished, blindfolding the agent during intermediate build phases.

---

## 3. Comparative Risk & Velocity Assessment

| Assessment Dimension | Plan Fork A (In-Place Hardening) | Plan Fork B (Greenfield Cutover) |
| :--- | :--- | :--- |
| **Blast Radius** | Minimal (Constrained to edited modules) | Total (Whole codebase affected at cutover) |
| **Test Suite Health** | 100% Green on every single commit | Broken / Fragmented until full completion |
| **Deployment Velocity** | Immediate incremental progress | Delayed until Phase 19/20 cutover |
| **Regression Likelihood** | Very Low (Caught immediately by test suite) | Very High (Hidden edge cases explode at cutover) |
| **Backward Compatibility** | Guaranteed 100% | Risky / Requires translation adapters |

---

## 4. The Locked Tactical Decision

We decisively **REJECT** Plan Fork B (Greenfield Clean-Room Cutover).

We **LOCK Plan Fork A: Continuous In-Place Evolutionary Hardening**:
1. **In-Place Evolution:** All subsequent build activities in Phases 12–15 will incrementally enhance `engine/` and `wwl_phase/` without breaking existing call conventions.
2. **Continuous Green Test Invariant:** No phase may be gated or closed unless `python -m unittest discover -s tests -t .` passes with zero failures and zero errors.
3. **Atomic Commit Cadence:** Every phase produces working, verified code and updated test suites committed directly to `origin/main`.

---

## 5. Verification & Acceptance Checklist

- [x] Phase 10 Restatement: Tactical build plan fork and path lock (SHOULDER_ANGELS II).
- [x] In-place evolution contrasted against greenfield cutover.
- [x] Comparative risk, velocity, and blast-radius matrix completed.
- [x] Plan Fork A (Continuous In-Place Evolutionary Hardening) decisively locked.
- [x] Zero lazy placeholder patterns present.
- [x] Ready for gate execution and atomic publication to `Bible/WWL-BIBLE-P10-shoulder-angels.md`.
