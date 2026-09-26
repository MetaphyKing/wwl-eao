# WWL-EAO: Unified Phased Autonomous Orchestration Kernel

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Architecture: Canal-Lock + SQLite WAL](https://img.shields.io/badge/Architecture-Canal--Lock%20%2B%20SQLite%20WAL-emerald.svg)]()
[![Tests: 71 Passed](https://img.shields.io/badge/Tests-71%20Passed%20(100%25)-brightgreen.svg)]()
[![Lifecycle: 30 Phases Gated](https://img.shields.io/badge/Lifecycle-30%20of%2030%20Phases%20Complete-blue.svg)]()

**WWL-EAO** fuses the disciplined canal-lock execution lifecycle of **Work Work Loop (WWL)** with the crash-resilient, transactional state engine of **Every Agent Orchestrator (EAO)**.

The result is a deterministic execution environment for autonomous AI agents that mathematically prevents hallucinated progress, out-of-order phase jumps, runaway token exhaustion, lazy code stubs (`# TODO`, `pass`), and unhandled process crashes.

---

## Architecture Overview

```
       ┌────────────────────────────────────────────────────────┐
       │                  wwl CLI / Agent Interface            │
       │       (start -> continue -> gate -> close -> rollback)  │
       └───────────────────────────┬────────────────────────────┘
                                   │
             ┌─────────────────────┴─────────────────────┐
             ▼                                           ▼
┌───────────────────────────────┐           ┌───────────────────────────────┐
│     Canal Lock & Gating       │           │    EAO Transaction Journal    │
│    (Dual-Pass Verification)   │           │       (SQLite WAL Engine)     │
├───────────────────────────────┤           ├───────────────────────────────┤
│ • AST Anti-Lazy Visitor       │           │ • Monotonic Prime Task IDs    │
│ • Monotonic Phase Guard       │           │ • Fused Intent + Budget Deduct│
│ • Substantive Word Densities  │           │ • Terminal Event Confirmation │
│ • 6-Axis Qualitative Scoring  │           │ • Self-Healing WAL Recovery   │
│ • Atomic Rollback & State Rewind │        │ • < 2ms Write Latency         │
└───────────────────────────────┘           └───────────────────────────────┘
             │                                           │
             └─────────────────────┬─────────────────────┘
                                   ▼
       ┌────────────────────────────────────────────────────────┐
       │             Multi-Surface Presentation & UX            │
       │   [ASCII HUD]   [JSON Telemetry]   [Markdown Audit]    │
       └────────────────────────────────────────────────────────┘
```

---

## Core Capabilities & Operational Mechanics

### 1. The Canal Lock: Anti-Hallucination & Anti-Lazy Gates
In typical agent workflows, an LLM often claims "I wrote the service and verified tests" without producing functional code. WWL-EAO mathematically stops this:
- **Monotonic Phase Enforcement:** Tasks advance strictly phase-by-phase across two 30-phase spines (`BIBLE` 01–20 and `BUILD` 21–30). Any attempt to jump phases triggers an immediate sequence-jump abort.
- **Pass 1 AST Preflight Parsing:** Inspects submitted Python code using a custom AST visitor (`AntiLazyVisitor`). Rejects trivial `pass`, `...`, and bare `raise NotImplementedError` bodies (while permitting formal `@abstractmethod` and `@overload` interfaces).
- **Prohibited Token Scans:** Flat-out rejects files containing `# TODO`, `// TODO`, or `<!-- TODO -->` placeholders.
- **Pass 2 Qualitative Scoring:** Evaluates composite score cards across 6 qualitative axes (Intent, Scope, Evidence, Completeness, Fit, Next) with a mandatory 99.0/100 threshold and automatic loop-breaking on 3 consecutive failures.

### 2. Transactional SQLite WAL State Machine
Instead of relying on fragile in-memory context or loose markdown scratchpads:
- **Write-Ahead Logging (WAL):** High-throughput, non-blocking concurrent reads and writes (`journal_mode=wal`, `synchronous=NORMAL`).
- **Cryptographic Prime Task IDs:** Monotonically increasing, collision-proof task identifiers issued via `Prime(prime_id)` (`<prime_id>-<seq>-<hex>`).
- **Fused Intent + Budget Decrement:** Every action requires an `intent_with_budget()` transaction that claims quota before work begins. If budget is zero or negative, the engine throws `BudgetExhausted`, halting runaway subagents.
- **Reconciliation Invariants:** Replays all intents against terminals upon reopening. Guarantees zero orphaned intents or unverified terminals.

### 3. Unified Programmatic Engine Gateway (`WWLEAOEngine`)
Any agent or script can interact with the combined system programmatically:
```python
from engine.api import WWLEAOEngine

# Initialize engine with SQLite WAL and canal-lock state
engine = WWLEAOEngine(root_dir="C:/dev/GitHub/wwl-eao")

# Allocate execution budget and record task intent
engine.allocate_budget(run_id="run_01", amount=10, epoch=1)
task_id = engine.issue_task_id()
engine.record_intent(task_id, payload={"action": "build_service"})

# Confirm completion
engine.record_terminal(task_id, payload={"status": "SUCCESS"})

# Run dual-pass gate validation on a draft artifact and code file
result = engine.gate_phase(
    phase=26,
    slug="verify",
    draft_path="drafts/WWL-BUILD-P26-verify.md",
    publish_path="build/WWL-BUILD-P26-verify.md",
    code_path="tests/test_package_build_verify.py"
)
```

### 4. Multi-Surface Presentation & HUD
Operators and agents do not need to query raw databases to inspect status:
- **Terminal HUD (`wwl status --hud`):** Displays real-time ASCII progress meters, current phase, active spine, and lock status.
- **JSON Telemetry (`wwl status --format json`):** Emits structured, machine-readable pipeline telemetry for automated dashboards.
- **Audit Markdown (`wwl status --format markdown`):** Renders clean, tabular markdown audit reports of the full phase history.

### 5. Safe Administrative Rollback
If upstream defects are identified at later phases:
```bash
wwl rollback --phase 26 --reason "Upstream regression detected"
```
The state machine safely rewinds `current_phase` to 26 using atomic file replacement with exponential backoff on Windows (`WinError 32` defense), appends an immutable `ROLLBACK` audit entry, and aligns `wwl_run.json` for Phase 27 resumption.

---

## 30-Phase Milestone Ledger

The complete 30-phase lifecycle is 100% implemented, gated, and published on disk:

### BIBLE Spine (Phases 01–20: Specification & Clean-Room Prototypes)
- **P01 `IDEA`**: Core system summary manifesto (`Bible/WWL-BIBLE-P01-system-summary.md`)
- **P02 `BREAK_OLD`**: Autopsy of brittle loops and legacy agent traps (`Bible/WWL-BIBLE-P02-break-old.md`)
- **P03 `BREAK_NEW`**: Preemptive stress analysis of prospective designs (`Bible/WWL-BIBLE-P03-break-new.md`)
- **P04 `RESEARCH_HUNT`**: Exhaustive precedent hunt across academic & industrial architectures (`Bible/WWL-BIBLE-P04-precedent-hunt.md`)
- **P05 `SHOULDER_ANGELS` I**: Dialectical thesis, antithesis, and synthesis (`Bible/WWL-BIBLE-P05-shoulder-angels.md`)
- **P06 `BRAINSTORM`**: Divergent idea generation and creative feature inventory (`Bible/WWL-BIBLE-P06-brainstorm.md`)
- **P07 `DESIGN`**: High-level systems architecture and schema contracts (`Bible/WWL-BIBLE-P07-design.md`)
- **P08 `IMPROVE`**: Hardening AST preflight visitor checks & Windows atomic renames (`Bible/WWL-BIBLE-P08-improve.md`)
- **P09 `PLAN`**: Monotonic 30-phase roadmaps & rollback specifications (`Bible/WWL-BIBLE-P09-plan.md`)
- **P10 `SHOULDER_ANGELS` II**: Mid-flight architectural review and consensus alignment (`Bible/WWL-BIBLE-P10-shoulder-angels.md`)
- **P11 `HUNDRED_GUARANTEE`**: Provable safety guarantees: zero data loss, zero runaway loops (`Bible/WWL-BIBLE-P11-hundred-guarantee.md`)
- **P12 `SPEC`**: Formal engineering specifications, CLI interfaces, and schemas (`Bible/WWL-BIBLE-P12-spec.md`)
- **P13 `BUILD`**: Prototype implementation of `p13b_prime.py` and `hybrid_gate_harness.py` (`Bible/WWL-BIBLE-P13-prototype-build.md`)
- **P14 `TEST`**: Core test suite authoring and unit harness verification (`Bible/WWL-BIBLE-P14-test.md`)
- **P15 `BUG_HUNT`**: Anti-lazy regex refinement and AST visitor calibration (`Bible/WWL-BIBLE-P15-bug-hunt.md`)
- **P16 `BREAK`**: Hostile fault injection against database locks (`Bible/WWL-BIBLE-P16-break.md`)
- **P17 `OPTIMIZE`**: Transaction throughput profiling and SQLite WAL pragma tuning (`Bible/WWL-BIBLE-P17-optimize.md`)
- **P18 `ALPHA`**: Isolated end-to-end clean-room alpha loop execution (`Bible/WWL-BIBLE-P18-alpha.md`)
- **P19 `BETA`**: Release candidate packaging, CLI bindings, and cross-platform verification (`Bible/WWL-BIBLE-P19-beta.md`)
- **P20 `PRODUCTION_V1`**: Master BIBLE spine milestone freeze (`Bible/WWL-BIBLE-P20-production-v1.md`)

### BUILD Spine (Phases 21–30: Production Engine & Interface Construction)
- **P21 `INVENTORY`**: File tree audit and dependency cataloging (`build/WWL-BUILD-P21-inventory.md`)
- **P22 `ENGINE`**: High-level `engine.api.WWLEAOEngine` wrapper and `pyproject.toml` packaging (`build/WWL-BUILD-P22-engine.md`)
- **P23 `INTERFACE`**: Terminal HUD status renderer with ASCII progress meters (`build/WWL-BUILD-P23-interface.md`)
- **P24 `SURFACES`**: Multi-surface exporters (`json`, `markdown`, `telemetry`) (`build/WWL-BUILD-P24-surfaces.md`)
- **P25 `TESTS`**: Full-pipeline multi-phase end-to-end simulation matrix (`build/WWL-BUILD-P25-tests.md`)
- **P26 `VERIFY`**: SQLite journal replay, budget reconciliation, and packaging tests (`build/WWL-BUILD-P26-verify.md`)
- **P27 `BUG_HUNT_LIVE`**: Runtime fuzzing, binary/blob payloads, and path traversal defense (`build/WWL-BUILD-P27-bug-hunt-live.md`)
- **P28 `BREAK_HOSTILE`**: Chaos engineering, abrupt power-cut recovery, and negative budget guards (`build/WWL-BUILD-P28-break-hostile.md`)
- **P29 `OPTIMIZE`**: B-tree index verification, query plans, and sub-2ms write benchmarks (`build/WWL-BUILD-P29-optimize.md`)
- **P30 `PRODUCTION_PATCH`**: Final certification, lock release verification, and distribution freeze (`build/WWL-BUILD-P30-production-patch.md`)

---

## Test Suite Status: 71 / 71 Passing (100%)

The automated test suite runs via standard `pytest`:
```bash
python -m pytest
```

```text
============================= test session starts =============================
platform win32 -- Python 3.13.14, pytest-8.4.1, pluggy-1.6.0
rootdir: C:\dev\GitHub\wwl-eao
configfile: pyproject.toml
testpaths: tests
collected 71 items

tests\test_alpha_e2e_isolated.py .                                       [  1%]
tests\test_ast_preflight_gate.py .....                                   [  8%]
tests\test_beta_release_candidate.py ...                                 [ 12%]
tests\test_bind.py ....                                                  [ 18%]
tests\test_break_hostile_live.py ....                                    [ 23%]
tests\test_build_e2e_matrix.py ..                                        [ 26%]
tests\test_build_p13.py ....                                             [ 32%]
tests\test_classify.py ...                                               [ 36%]
tests\test_engine_api.py .                                               [ 38%]
tests\test_fault_injection.py ....                                       [ 43%]
tests\test_gate.py ......                                                [ 52%]
tests\test_hud.py ...                                                    [ 56%]
tests\test_live_bug_hunt.py ....                                         [ 61%]
tests\test_optimize_benchmarks.py ...                                    [ 66%]
tests\test_package_build_verify.py ..                                    [ 69%]
tests\test_parse_start.py ....                                           [ 74%]
tests\test_performance_benchmarks.py ..                                  [ 77%]
tests\test_phase_guard.py ...                                            [ 81%]
tests\test_production_patch.py ...                                       [ 85%]
tests\test_rollback_cli.py ..                                            [ 88%]
tests\test_sqlite_concurrency.py ..                                      [ 91%]
tests\test_surfaces.py ..                                                [ 94%]
tests\test_token.py ....                                                 [100%]

============================= 71 passed in 5.50s ==============================
```

---

## Quickstart CLI Usage

Install the package in editable mode:
```bash
pip install -e .
```

### Common Commands
```bash
# Check status with ASCII HUD
wwl status --hud

# Export structured JSON telemetry
wwl status --format json

# Export tabular Markdown audit report
wwl status --format markdown

# Start a new project run
wwl start --root . --idea "Build My Project" --spine BUILD

# Gate a phase draft
wwl gate --root . --draft drafts/WWL-BUILD-P01.md --phase 1 --slug system-summary --publish Build/WWL-BUILD-P01.md --code my_code.py

# Close a completed phase and advance canal locks
wwl close --phase 1 --spine BUILD --locks "none"

# Roll back safely if upstream issues emerge
wwl rollback --phase 0 --reason "Resetting to clean baseline"
```

---

## License
MIT License. Copyright 2026 Team Brain / Metaphy LLC.
