# WWL-EAO: Unified Phased Autonomous Orchestration Kernel

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Architecture: Canal-Lock + Flat Prime](https://img.shields.io/badge/Architecture-Canal--Lock%20%2B%20Flat%20Prime-emerald.svg)]()
[![Gates: Fail-Closed SQLite WAL](https://img.shields.io/badge/Gates-Fail--Closed%20SQLite%20WAL-purple.svg)]()

**WWL-EAO** fuses the disciplined canal-lock execution lifecycle of **Work Work Loop (WWL)** with the high-concurrency, fail-closed multi-agent orchestration engine of **EAO (Every Agent Orchestrator)**. 

The result is a deterministic execution environment for autonomous agents, preventing hallucinations, out-of-order phase jumps, token exhaustion, and half-implemented code.

---

## Core Pillars

### 1. Phased Canal-Lock Execution (WWL)
No agent is permitted to execute multiple phases at once or skip forward into implementation without architectural proofs:
- **SPINE BIBLE (01–20):** Systematic conceptualization, adversarial breaking of previous approaches (`BREAK_OLD`), hostile self-audits (`BREAK_NEW`), dual-angle architectural forks (`SHOULDER_ANGELS`), 100% guarantee proof checklists, and production specifications.
- **SPINE BUILD (21–30):** Full-stack file creation on disk, engine and interface wiring, hostile test suites, live defect hunting, and atomic patch generation.
- **Strict In-Stride Gate:** Every phase must pass Pass 1 (programmatic content, anti-lazy regex scanning, syntax compile) and SQLite WAL journal reconciliation before publishing.

### 2. Flat Prime Autonomous Engine (EAO)
- **SQLite WAL Journaling:** Real-time state persistence with zero-loss durability across restarts and multi-agent dispatches.
- **Fail-Closed Gate Predicates:** Uncompromising verification ensuring task IDs, artifacts, stay IDs, and ledger rows match precisely.
- **P13b Retrospective Broker:** Continuous retrospective analysis logging diagnostic crash data and suggesting split-phase remediations when complexity limits are approached.
- **Anti-Lazy AST & Regex Defense:** Strictly enforces zero placeholder comments (`# TODO`, `// TODO`, `[insert code here]`, `# rest of code`) and verifies syntax trees on all code files.

---

## Repository Architecture

```
wwl-eao/
├── core/                       # EAO Kernel specifications and master briefs
│   ├── EAO-MASTER-BRIEF.md     # Architectural blueprint of the EAO dispatch kernel
│   └── README.md               # Guide to core primitives and state invariants
├── docs/                       # Operational documents and prompts
│   ├── START_ANY_TASK.txt      # Canonical bootstrap seed for initiating any task
│   ├── start-prompt.md         # Full prompt template for LLM and agent runs
│   ├── WORK_WORK_LOOP_v1.md    # Complete WWL operational manual
│   └── WWL_EAO_v1.md           # Unified WWL-EAO engine specification
├── engine/                     # Runtime execution engine and gating harness
│   ├── hybrid_gate_harness.py  # Dual-pass fail-closed gate harness (Pass 1 + Pass 2)
│   ├── eao_kernel_loop.py      # SQLite WAL journal & dispatch kernel
│   ├── predicates.py           # Boolean evaluation logic for gate pass/fail
│   ├── retrospective_broker.py # Diagnostic crash logging & subphase split handler
│   └── ML-REPORT-TEMPLATE.md   # Zero-bloat structured compiler report template
├── wwl_phase/                  # CLI and tooling for canal-lock lifecycle
│   ├── bind.py                 # Inbound task & spine binding
│   ├── gate.py                 # Gate verification & atomic artifact publisher
│   ├── close.py                # Outbound phase closure & token tracking
│   ├── classify.py             # Diagnostic harness exit-code analyzer
│   └── state.py                # State continuity and run-tracking logic
└── tests/                      # Automated test suite (100% coverage on gates)
```

---

## Quickstart

### 1. Installation & Environment
Ensure Python 3.10+ is installed:
```bash
git clone https://github.com/MetaphyKing/wwl-eao.git
cd wwl-eao
python -m unittest discover -s tests -t .
```

### 2. Initiating a Phased Task
To run any project through the canal lock:
```bash
# 1. Bind Phase 01 (IDEA)
python -m wwl_phase bind --root . --action start --idea "Build My Project" --spine BIBLE --locks "none"

# 2. Stage Draft Artifact
# Work privately, implement all required code files and draft artifact into drafts/

# 3. Pass Gate & Publish
python -m wwl_phase gate --root . --draft drafts/WWL-BIBLE-P01-system-summary.md --phase 1 --slug system-summary --publish Bible/WWL-BIBLE-P01-system-summary.md

# 4. Close Phase & Output Best Next Prompt
python -m wwl_phase close --phase 1 --spine BIBLE --locks "none"
```

---

## Zero-Lazy Rule of Engagement
When working within WWL-EAO, agents must follow these cardinal rules:
1. **Never mock or stub required code:** When a phase requires code or tests, create complete, working files directly on disk.
2. **Fix defects in-stride:** Never defer syntax errors or broken tests to "future phases".
3. **Strict canal lock:** Complete and deliver only the current phase. Emit the exact gate line:
   ```
   Phase N of Y. Prompt continue to proceed to the next phase.
   ```
   accompanied by the fenced `BEGIN_WWL ... END_WWL` tokenized prompt, and immediately stop.

---

## License
MIT License. See [LICENSE](LICENSE) for details.
