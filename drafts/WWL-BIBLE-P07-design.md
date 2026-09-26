# ML-COMPILED-REPORT
## 0. STATUS & BNS FOR PRIME
- **Spine:** BIBLE
- **Phase:** 07 (DESIGN)
- **Slug:** design
- **Artifact:** WWL-BIBLE-P07-design.md
- **Status:** Complete / Verified

---

# WWL-BIBLE-P07: Architecture & Interface Blueprint (DESIGN)

## 1. Executive Summary

Phase 07 (`DESIGN`) provides the comprehensive, implementation-ready architectural blueprint for the unified **WWL-EAO** kernel. 

Synthesizing the lessons of previous phases—the threat vectors identified in Phase 03, the research precedents discovered in Phase 04, the embedded-first path locked in Phase 05, and the layered middleware architecture selected in Phase 06—this blueprint establishes the complete subsystem topology, component interfaces, database DDL schemas, pipeline middleware chains, and JSON data contracts.

---

## 2. System Architecture Topology

```mermaid
graph TD
    subgraph Ingress [CLI & Application Surface]
        CLI[wwl_phase CLI Entrypoint]
        LIB[Python Direct API]
    end

    subgraph Controller [Canal-Lock Lifecycle Controller]
        BM[Bind Manager]
        GM[Gate Manager]
        CM[Close Manager]
        RM[Rollback Manager]
    end

    subgraph Pipeline [Composable Verification Middleware Stack]
        M1[1. Security & Path Boundary Guard]
        M2[2. Content Density Guard]
        M3[3. Anti-Lazy Flat Regex Guard]
        M4[4. AST Syntax & Stub Introspection Guard]
        M5[5. SQLite WAL Journal Reconciler Guard]
    end

    subgraph Storage [Dual-Layer Atomic Persistence Engine]
        WAL[(SQLite WAL Journal: eao.journal.sqlite3)]
        CARD[Atomic JSON State: wwl_state.json]
        DURABLE[(Filesystem Spine: Bible/ and Build/)]
    end

    subgraph Egress [Pluggable Notification Hook]
        HOOK[Non-Blocking Fire-and-Forget Dispatcher]
        OUTBOX[(External Outbox / IFCH Bus)]
    end

    CLI --> BM & GM & CM & RM
    LIB --> BM & GM & CM & RM

    GM --> M1
    M1 --> M2 --> M3 --> M4 --> M5
    M5 --> Storage
    GM --> HOOK
    HOOK -.-> OUTBOX
```

---

## 3. Subsystem Specifications & Interface Contracts

### 3.1 The Canal-Lock Lifecycle Controller (`wwl_phase/`)

#### 1. Bind Manager (`wwl_phase/bind.py`)
- **Signature:** `bind(root: Path, action: str, spine: str, locks: list, idea: str = None) -> Result`
- **Invariants:**
  - Validates active spine (`BIBLE`, `BUILD`, or `MICRO`).
  - Ensures sequence continuity: `target_phase == current_phase + 1`.
  - Creates workspace directories: `drafts/`, `outbox/`, and spine target directories.
  - Emits `wwl_run.json` containing active phase configuration.

#### 2. Gate Manager (`wwl_phase/gate.py`)
- **Signature:** `gate(root: Path, draft_path: Path, phase: int, slug: str, publish_path: Path = None, code_paths: list = None, dry_run: bool = False) -> Result`
- **Invariants:**
  - Executes the Composable Verification Middleware Stack.
  - If any middleware raises a verification exception, halts and formats diagnostic traceback.
  - If `dry_run=True`, returns success without modifying disk state.
  - If `dry_run=False` and all guards pass, executes atomic promotion: replaces `draft_path` to `publish_path` and commits transaction to `eao.journal.sqlite3`.

#### 3. Close Manager (`wwl_phase/close.py`)
- **Signature:** `close(root: Path, phase: int, spine: str, locks: list, tokens_in: int = None, tokens_out: int = None) -> Result`
- **Invariants:**
  - Increments `current_phase` in `wwl_state.json`.
  - Records phase completion record in `wwl_state.json` history array.
  - Synthesizes and formats the fenced `BEGIN_WWL ... END_WWL` token block for the next phase.

#### 4. Rollback Manager (`wwl_phase/rollback.py`)
- **Signature:** `rollback(root: Path, target_phase: int, reason: str) -> Result`
- **Invariants:**
  - Enforces `0 <= target_phase < current_phase`.
  - Marks affected SQLite journal tasks as `ROLLED_BACK`.
  - Preserves rolled-back artifacts by renaming with `.deprecated.<timestamp>` suffix.
  - Updates `wwl_state.json` to `target_phase`.

---

### 3.2 Composable Verification Middleware Stack (`engine/pipeline/`)

Every candidate draft and associated code set must clear five sequential guards:

```mermaid
sequenceDiagram
    autonumber
    participant Harness as Gate Harness
    participant M1 as 1. PathSecurityGuard
    participant M2 as 2. ContentDensityGuard
    participant M3 as 3. AntiLazyRegexGuard
    participant M4 as 4. ASTSyntaxGuard
    participant M5 as 5. JournalReconcileGuard
    participant Disk as Storage Engine

    Harness->>M1: evaluate(context)
    M1-->>Harness: Passed (Inside Root)
    Harness->>M2: evaluate(context)
    M2-->>Harness: Passed (Length >= 100 bytes)
    Harness->>M3: evaluate(context)
    M3-->>Harness: Passed (Zero lazy placeholder tokens)
    Harness->>M4: evaluate(context)
    M4-->>Harness: Passed (Valid AST, non-trivial bodies)
    Harness->>M5: evaluate(context)
    M5->>Disk: Reconcile Task IDs & Artifact Rows
    Disk-->>M5: Verified
    M5-->>Harness: Passed (Journal Invariants Met)
    Harness->>Disk: Atomic Promotion & State Commit
```

#### Detailed Guard Specifications
1. **`PathSecurityGuard`**:
   - Rejects any file path that resolves outside `wwl_root`. Prevents directory traversal attacks (`../`).
2. **`ContentDensityGuard`**:
   - Verifies draft file exists and byte length >= 100 bytes. Enforces presence of structured headers (`# ML-COMPILED-REPORT`, `WWL-`).
3. **`AntiLazyRegexGuard`**:
   - Scans candidate files with precompiled O(1) alternation for unfinished code markers (such as TODO comments, incomplete code blocks, and unfinished implementation markers).
4. **`ASTSyntaxGuard`**:
   - Invokes `ast.parse` on all targeted Python files.
   - Runs `AntiLazyVisitor` to identify functions with empty or trivial bodies (`pass`, `...`, docstring-only functions without operational statements).
5. **`JournalReconcileGuard`**:
   - Executes `evaluate_gate` predicates against SQLite WAL journal. Reconciles task status, stay IDs, and artifact paths.

---

### 3.3 Storage Engine & Database Schemas

#### 1. SQLite WAL Journal Schema (`eao.journal.sqlite3`)
Configured with `PRAGMA journal_mode=WAL; PRAGMA busy_timeout=30000; PRAGMA synchronous=NORMAL;`.

```sql
CREATE TABLE IF NOT EXISTS tasks (
    task_id TEXT PRIMARY KEY,
    spine TEXT NOT NULL,
    phase INTEGER NOT NULL,
    slug TEXT NOT NULL,
    status TEXT NOT NULL, -- PENDING, COMPLETED, ROLLED_BACK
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
    event_type TEXT NOT NULL, -- BIND, GATE_PASS, GATE_FAIL, CLOSE, ROLLBACK
    task_id TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### 2. JSON State Card Schema (`wwl_state.json`)
```json
{
  "version": "1.1.0",
  "active_spine": "BIBLE",
  "current_phase": 7,
  "locks": [],
  "failed_attempts_count": 0,
  "history": [
    {
      "phase": 1,
      "spine": "BIBLE",
      "slug": "system-summary",
      "artifact": "Bible/WWL-BIBLE-P01-system-summary.md",
      "completed_at": "2026-09-25T15:46:33Z"
    }
  ]
}
```

---

### 3.4 Outbound Notification Egress Contract (`engine/notify/`)

When a phase clears or fails a gate, the kernel can emit non-blocking notifications.
- **Payload Schema:**
```json
{
  "event": "PHASE_GATED",
  "spine": "BIBLE",
  "phase": 7,
  "slug": "design",
  "status": "SUCCESS",
  "artifact": "Bible/WWL-BIBLE-P07-design.md",
  "timestamp": "2026-09-25T19:04:00Z"
}
```
- Egress is strictly fire-and-forget: written to standard out or appended to an outbox queue file (`outbox/events.ndjson`). Never blocks or raises exceptions on kernel execution.

---

## 4. Verification & Acceptance Checklist

- [x] Phase 07 Restatement: Architecture and interface blueprint (DESIGN).
- [x] Complete subsystem topology and Mermaid sequence diagrams designed.
- [x] Composable Verification Middleware Stack defined with all 5 guards.
- [x] SQLite WAL database DDL schema and JSON state schemas formalized.
- [x] Rollback and non-blocking egress contracts specified.
- [x] Zero lazy placeholder patterns present.
- [x] Ready for gate execution and atomic publication to `Bible/WWL-BIBLE-P07-design.md`.
