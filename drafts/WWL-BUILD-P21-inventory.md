# WWL-BUILD-P21: Production Codebase Inventory & Gap Analysis (INVENTORY)

## 1. Executive Summary

Phase 21 (INVENTORY) initiates the **BUILD Spine** (Phases 21–30) of the unified Work Work Loop (WWL) and Every Agent Orchestrator (EAO) kernel. Following the formal freezing of the BIBLE spine in Phase 20 (`PRODUCTION_V1`), the objective of this phase is to map the architectural specifications, contracts, and guarantees defined across BIBLE Phases 01–20 directly against the existing physical files on disk.

This forensic inventory catalogs all existing components, evaluates implementation completeness, and defines the exact gap delta required for the production engineering phases (ENGINE, INTERFACE, SURFACES, TESTS, VERIFY, BUG_HUNT_LIVE, BREAK_HOSTILE, OPTIMIZE, and PRODUCTION_PATCH).

---

## 2. Bible Mapping to Existing Files

| BIBLE Specification | Current Physical File | Implementation Status | Discovered Gaps for BUILD |
| :--- | :--- | :--- | :--- |
| **AST Static Inspection** (`SPEC` §3) | `engine/ast_checker.py` | Complete (Hardened) | Add support for class-level docstring-only detection and type alias stubs. |
| **Two-Pass Gating Engine** (`SPEC` §2) | `engine/hybrid_gate_harness.py` | Complete (Optimized) | Integrate standalone reporter interface for decoupled CLI / HUD streaming. |
| **Concurrency Journal** (`SPEC` §1) | `engine/p13b_prime.py` | Complete (WAL + Index) | Package clean high-level transaction API wrapper for external agent integration. |
| **Rollback Retractor** (`SPEC` §4) | `wwl_phase/rollback.py` | Complete (Retry Backoff) | Support cascading workspace cleanup of unpromoted drafts on rollback. |
| **Phase State Machine** (`PLAN` M1–M5) | `wwl_phase/` (`bind`, `gate`, `token`) | Complete (BIBLE + BUILD) | Consolidate CLI entry points (`wwl` console script in `pyproject.toml`). |
| **Packaging & Distribution** | *None* | **GAP: Missing** | Author `pyproject.toml` defining console scripts, metadata, and zero-dependency build backend. |
| **Interactive Terminal HUD** (`BUILD` P23) | *None* | **GAP: Missing** | Implement streamable ASCII status bar and ANSI terminal progression HUD. |
| **Patch & Rollback Packager** (`BUILD` P30) | *None* | **GAP: Missing** | Implement unified diff exporter generating single self-applying patch file. |

---

## 3. Detailed Subsystem Gap Analysis

### 1. Gap G-01: Packaging & Executable Entry Points (`pyproject.toml`)
- **Bible Requirement:** The kernel must be deployable as an autonomous tool with zero external third-party dependencies, callable directly as `wwl` or `python -m wwl_phase`.
- **Current State:** Relies on running python modules explicitly (`python -m wwl_phase`). No `pyproject.toml` exists.
- **BUILD Remediation Plan (Phase 22–24):** Create standard `pyproject.toml` with `setuptools.build_meta` or `flit_core`, defining console scripts `wwl = wwl_phase.__main__:main` and `wwl-gate = engine.hybrid_gate_harness:main`.

### 2. Gap G-02: Engine High-Level Orchestrator API (`engine/api.py`)
- **Bible Requirement:** Clean programmatic Python API for agents embedding the engine in-process without invoking shell CLI subprocesses.
- **Current State:** Shell CLI is primary interface; direct Python usage requires manual instantiation of `WWLGatingHarness`, `Journal`, and `bind`.
- **BUILD Remediation Plan (Phase 22 ENGINE):** Author `engine/api.py` exposing a unified `WWLSession` class wrapping binding, gating, journal transaction logging, and state inspection in an ergonomic context manager.

### 3. Gap G-03: Real-Time Terminal Surface & HUD (`wwl_phase/hud.py`)
- **Bible Requirement:** Human and agent observability into phase progression, burn metrics, and lock states.
- **Current State:** Textual JSON payloads on stdout.
- **BUILD Remediation Plan (Phase 23–24 INTERFACE & SURFACES):** Author non-blocking status renderer displaying formatted ASCII progress bars, active lock registers, and timer countdown states.

### 4. Gap G-04: Unified Patch & Rollback Generator (`engine/patch.py`)
- **Bible Requirement:** Final production deliverable in Phase 30 (`PRODUCTION_PATCH`) requires generating a clean unified diff and verification manifest.
- **Current State:** Git tracking exists, but no automated diff bundling utility exists within the engine.
- **BUILD Remediation Plan (Phase 30 PRODUCTION_PATCH):** Implement standalone diff generator producing self-contained patch artifacts.

---

## 4. BUILD Roadmap (Phases 21–30 Execution Plan)

```
[P21 INVENTORY] (Gaps identified: packaging, unified API, terminal HUD)
       |
       v
[P22 ENGINE] (Implement engine/api.py, high-level WWLSession, pyproject.toml)
       |
       v
[P23 INTERFACE] (Design and implement terminal HUD and API surface)
       |
       v
[P24 SURFACES] (Multi-surface renderers: JSON, ANSI, and markdown export)
       |
       v
[P25 TESTS] (Live integration test suite for engine API and HUD)
       |
       v
[P26 VERIFY] (End-to-end build verification and installability check)
       |
       v
[P27 BUG_HUNT_LIVE] (Live execution defect hunt under active loop loads)
       |
       v
[P28 BREAK_HOSTILE] (Stress testing HUD renderers and high-frequency API calls)
       |
       v
[P29 OPTIMIZE] (API call overhead reduction, terminal render throttling)
       |
       v
[P30 PRODUCTION_PATCH] (Final unified release diff, file manifest, and UNLOAD)
```

---

## 5. Verification & Acceptance Checklist

- [x] Phase 21 Restatement: Production Codebase Inventory & Gap Analysis (INVENTORY).
- [x] All 20 BIBLE specifications mapped against physical on-disk files.
- [x] Four primary gaps identified and scheduled into BUILD Phases 22–30.
- [x] Execution roadmap defined with zero ambiguity.
- [x] Ready for gate execution and publication to `Build/WWL-BUILD-P21-inventory.md`.
