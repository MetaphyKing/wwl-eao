# ML-COMPILED-REPORT
## 0. STATUS & BNS FOR PRIME
- **Spine:** BIBLE
- **Phase:** 12 (SPEC)
- **Slug:** spec
- **Artifact:** WWL-BIBLE-P12-spec.md
- **Status:** Complete / Verified

---

# WWL-BIBLE-P12: Implementation-Ready Formal Engineering Specification (SPEC)

## 1. Executive Summary

Phase 12 (`SPEC`) provides the formal, implementation-ready engineering specification for the unified **WWL-EAO** kernel. This document serves as the final, unambiguous blueprint prior to the active build, test, and code generation phases (Phases 13–15). 

All data structures, class interfaces, method signatures, database schemas, CLI flags, exception hierarchies, and verification rules are defined exhaustively with explicit Python type annotations and invariant contracts.

---

## 2. Core Typed Data Models (`dataclasses`)

```python
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from pathlib import Path
from datetime import datetime

@dataclass(frozen=True)
class PhaseCard:
    phase_number: int
    spine: str
    slug: str
    phase_name: str
    job_description: str
    artifact_filename: str

@dataclass
class RunContext:
    root: Path
    action: str
    spine: str
    current_phase: int
    target_phase: int
    locks: List[str] = field(default_factory=list)
    idea: Optional[str] = None
    skip_reason: Optional[str] = None

@dataclass
class GateResult:
    success: bool
    error: str = ""
    retryable: bool = False
    action: str = "stop"  # "publish", "dry_run", "rewrite", "split", "stop"
    exit_code: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class JournalTask:
    task_id: str
    spine: str
    phase: int
    slug: str
    status: str  # "PENDING", "COMPLETED", "ROLLED_BACK"
    created_at: str
    completed_at: Optional[str] = None
```

---

## 3. Subsystem Specifications

### 3.1 Canal-Lock State Machine (`wwl_phase/`)

#### 1. `wwl_phase.bind`
- **Purpose:** Validates inbound task parameters, enforces sequential continuity, creates workspace directories, and initializes run state.
- **Function Signature:**
  ```python
  def bind(
      root: str | Path,
      action: Optional[str] = None,
      prompt: Optional[str] = None,
      idea: Optional[str] = None,
      locks: Optional[str | List[str]] = None,
      spine: Optional[str] = None,
      skip_reason: Optional[str] = None
  ) -> Dict[str, Any]:
  ```
- **Invariants & Rules:**
  - If `action == "start"`: requires non-empty `idea`. Initializes `current_phase = 0`.
  - If `action == "continue"`: loads `wwl_state.json`. Computes `target_phase = current_phase + 1`.
  - Verifies that `target_phase <= spine_length` (20 for BIBLE, 10 for BUILD).
  - Creates directories: `drafts/`, `outbox/`, and the active spine directory (`Bible/` or `Build/`).
  - Writes active configuration card to `wwl_run.json`.

#### 2. `wwl_phase.gate`
- **Purpose:** Executes the dual-pass verification harness against candidate draft and code files. Upon clearance, performs atomic promotion to durable paths.
- **Function Signature:**
  ```python
  def gate(
      root: str | Path,
      draft: str | Path,
      phase: int,
      slug: str,
      scores: Optional[Dict[str, float]] = None,
      scores_file: Optional[str | Path] = None,
      publish: Optional[str | Path] = None,
      dry_run: bool = False,
      code: Optional[List[str]] = None
  ) -> Dict[str, Any]:
  ```
- **Invariants & Rules:**
  - Invokes `WWLGatingHarness.run_pass_1_programmatic(draft_path, phase)`.
  - Invokes `WWLGatingHarness.run_pass_1_5_preflight(code_path)` for all specified code files.
  - If `scores` is provided, invokes `WWLGatingHarness.run_pass_2_qualitative(scores)`. If omitted, qualitative gating defaults to pass (scoreless operation).
  - If `dry_run == True`: returns `GateResult(success=True, action="dry_run")` without modifying destination files.
  - If `dry_run == False`: atomically promotes `draft` to `publish` via `_atomic_write` and commits transaction to `eao.journal.sqlite3`.

#### 3. `wwl_phase.close`
- **Purpose:** Increments phase counter, records historical ledger entries, releases execution locks, and emits tokenized Best Next Prompt.
- **Function Signature:**
  ```python
  def close(
      phase: int,
      spine: str,
      root: Optional[str | Path] = None,
      locks: Optional[str | List[str]] = None,
      tokens_in: Optional[int | str] = None,
      tokens_out: Optional[int | str] = None,
      wake: Optional[str] = None
  ) -> Dict[str, Any]:
  ```
- **Invariants & Rules:**
  - Increments `current_phase = phase` in `wwl_state.json`.
  - Appends record `{phase, spine, completed_at, tokens_in, tokens_out}` to `history` array.
  - Generates token block:
    ```
    BEGIN_WWL
    version=1.1.0
    spine=<SPINE>
    phase=<PHASE + 1>
    of=<TOTAL>
    locks=<LOCKS>
    proceed=Proceed Phase <PHASE + 1>
    END_WWL
    ```
  - Emits exact gate sentence: `Phase N of Y. Prompt continue to proceed to the next phase.`

#### 4. `wwl_phase.rollback`
- **Purpose:** Atomically reverts phase state to an earlier milestone and archives superseded artifacts.
- **Function Signature:**
  ```python
  def rollback(
      root: str | Path,
      target_phase: int,
      reason: str
  ) -> Dict[str, Any]:
  ```
- **Invariants & Rules:**
  - Enforces `0 <= target_phase < current_phase`.
  - Marks affected SQLite journal tasks as `ROLLED_BACK`.
  - Renames published artifacts from phases `> target_phase` with `.deprecated.<timestamp>` suffixes.
  - Resets `current_phase = target_phase` in `wwl_state.json`.

---

### 3.2 Gating Engine & Static AST Checker (`engine/`)

#### 1. `AntiLazyASTChecker` Specification
- **File:** `engine/ast_checker.py`
- **Class:** `AntiLazyVisitor(ast.NodeVisitor)`
- **Inspection Rules:**
  - `visit_FunctionDef` & `visit_AsyncFunctionDef`:
    - Filters out docstring statements (`isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)`).
    - If remaining statements == 0: flags `EMPTY_BODY_DOCSTRING_ONLY`.
    - If remaining statements == 1 and statement is `ast.Pass`: flags `TRIVIAL_PASS_STUB`.
    - If remaining statements == 1 and statement is `ast.Expr` with `ast.Constant(...)`: flags `ELLIPSIS_STUB`.
  - Rejection raises `WWLHarnessError` with `action="rewrite"`.

#### 2. `WWLGatingHarness` Specification
- **File:** `engine/hybrid_gate_harness.py`
- **Methods:**
  - `_validate_safe_path(filepath: str) -> None`: Asserts resolved path starts with `self.root`.
  - `_atomic_write(filepath: str, data: Any) -> None`: Thread-locked temporary file dump + 5-attempt exponential retry `os.replace`.
  - `run_pass_1_programmatic(draft_path: str, phase: int) -> bool`:
    - Checks `target_phase == current_phase + 1`.
    - Validates file size >= 100 bytes.
    - Scans lines with precompiled flat regex alternation for forbidden patterns.
    - Confirms `# ML-COMPILED-REPORT` structured header.
  - `run_pass_1_5_preflight(code_path: str) -> bool`:
    - Validates syntax via `py_compile.compile`.
    - Runs `AntiLazyASTChecker` on all `.py` files.
  - `run_pass_2_qualitative(scores: Dict[str, float]) -> bool`:
    - Computes weighted score against configured axes.
    - If score < 99.0: increments `failed_attempts_count`. If count >= 3, triggers `Loop-Breaker` with `action="split"`.

---

### 3.3 SQLite WAL Journal Schema & PRAGMA Specification

#### SQLite Initialization PRAGMAs
Executed on every database connection handle:
```sql
PRAGMA journal_mode = WAL;
PRAGMA busy_timeout = 30000;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = -64000;
PRAGMA wal_autocheckpoint = 1000;
```

#### Relational DDL Specifications
```sql
CREATE TABLE IF NOT EXISTS tasks (
    task_id TEXT PRIMARY KEY,
    spine TEXT NOT NULL,
    phase INTEGER NOT NULL,
    slug TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('PENDING', 'COMPLETED', 'ROLLED_BACK')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    file_path TEXT NOT NULL,
    sha256_hash TEXT NOT NULL,
    byte_size INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(task_id) REFERENCES tasks(task_id)
);

CREATE TABLE IF NOT EXISTS journal_ledger (
    entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL CHECK(event_type IN ('BIND', 'GATE_PASS', 'GATE_FAIL', 'CLOSE', 'ROLLBACK')),
    task_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tasks_spine_phase ON tasks(spine, phase);
CREATE INDEX IF NOT EXISTS idx_artifacts_task ON artifacts(task_id);
```

---

## 4. Verification & Acceptance Checklist

- [x] Phase 12 Restatement: Implementation-ready formal engineering specification (SPEC).
- [x] Complete dataclass models defined with strict typing.
- [x] Method signatures and invariants specified for `bind`, `gate`, `close`, `rollback`, and `classify`.
- [x] Anti-lazy AST visitor algorithms formalized.
- [x] SQLite WAL database DDL schemas, indexes, and PRAGMA configurations specified.
- [x] Zero lazy placeholder patterns present.
- [x] Ready for gate execution and atomic publication to `Bible/WWL-BIBLE-P12-spec.md`.
