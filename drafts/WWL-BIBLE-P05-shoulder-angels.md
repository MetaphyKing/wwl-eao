# ML-COMPILED-REPORT
## 0. STATUS & BNS FOR PRIME
- **Spine:** BIBLE
- **Phase:** 05 (SHOULDER_ANGELS)
- **Slug:** shoulder-angels
- **Artifact:** WWL-BIBLE-P05-shoulder-angels.md
- **Status:** Complete / Verified

---

# WWL-BIBLE-P05: Safe vs. Bold Architectural Fork & Path Lock (SHOULDER_ANGELS)

## 1. Executive Summary

Phase 05 (`SHOULDER_ANGELS`) executes a formal dialectical evaluation of two divergent architectural philosophies for the **WWL-EAO** unified kernel. 

Following the [ShoulderAngels](https://github.com/MetaphyKing/ShoulderAngels) protocol, this phase presents the case for the **Conservative/Safe** path and the **Ambitious/Bold** path, rigorously forecasts the multi-year consequences of each, and locks a single, decisive architectural trajectory before commencing detailed design in Phase 06 and 07.

---

## 2. The Dialectical Fork

```mermaid
flowchart TD
    A[Architectural Fork: WWL-EAO Kernel Model] --> B[Angel 1: The Safe Path<br/>Embedded Local Synchronous CLI]
    A --> C[Angel 2: The Bold Path<br/>Distributed Daemon & Mesh Bus]
    
    B --> D[Strengths: Zero Daemons, 100% Deterministic, Air-Gapped Portability]
    B --> E[Weaknesses: Local Node Throughput Bounded]
    
    C --> F[Strengths: Fleet-Wide Parallelism, Dynamic Subagent Mesh]
    C --> G[Weaknesses: Network Partitions, Port Clashes, Zombie Daemons]
    
    D --> H[LOCKED SYNTHESIS: Embedded-First Core with Non-Blocking Bus Hooks]
    F --> H
```

---

### 2.1 Angel 1: The Safe Path (Embedded Synchronous CLI & Local WAL)

#### Architectural Definition
The entire WWL-EAO engine is built as a zero-daemon, strictly synchronous command-line and library interface. Every state change is driven by explicit tool calls (`bind`, `gate`, `close`) executed within the agent's immediate process tree. State resides entirely in local SQLite WAL databases (`eao.journal.sqlite3`) and human-readable JSON cards (`wwl_state.json`). There are no background services, open TCP ports, or long-lived daemon threads.

#### Arguments for the Safe Path
1. **Total Determinism & Crash-Safety:**
   - Because execution is synchronous and transaction-bound, there are no socket timeouts, unhandled HTTP drops, or dangling background workers.
2. **Zero Ambient Infrastructure Overhead:**
   - Works immediately on any workstation, CI/CD pipeline, Docker container, or air-gapped development environment without requiring background process privileges.
3. **Auditability & Forensics:**
   - If an error occurs, the exact standard error and exit code are immediately returned to the caller. Inspection requires only reading local files or SQLite tables.

#### The Downside of the Safe Path
- Cannot natively fan out background subagents across physical nodes without an external orchestrator.

---

### 2.2 Angel 2: The Bold Path (Distributed Daemon & Fleet Mesh Bus)

#### Architectural Definition
WWL-EAO operates as an always-on resident background service (a daemon process or Windows service) communicating over WebSockets, gRPC, and inter-process messaging buses (such as the IFCH bus). Multiple autonomous agents on separate physical machines (e.g., M1, AMD9, cloud workers) subscribe to the central kernel, leasing phases and executing parallel research hunts, distributed compile checks, and cluster-wide bug hunts.

#### Arguments for the Bold Path
1. **Massive Horizontal Scalability:**
   - A 20-phase spine could execute high-fanout phases (such as Phase 04 Research Hunt or Phase 14 Test Matrix) across dozens of parallel workers simultaneously.
2. **Real-Time Fleet Telemetry:**
   - A centralized daemon provides live dashboard telemetry, instant lock contention alerts, and global state visibility across all seats.

#### The Catastrophic Failure Mode of the Bold Path
1. **The Zombie Daemon Trap:**
   - As documented in recent fleet operations, background services running on developer workstations frequently suffer from silent process disconnects, port collisions, stale state caches, and unmonitored execution loops that burn tokens or lock resources without user visibility.
2. **Network Partition Vulnerability:**
   - A momentary Wi-Fi disconnect or DNS hiccup between nodes during an atomic phase gate can trigger partial commits, orphaned locks, and distributed state divergence.

---

## 3. The Multi-Horizon Forecast

| Evaluation Vector | The Safe Path | The Bold Path |
| :--- | :--- | :--- |
| **Immediate (Days 1–30)** | 100% test reliability; zero setup friction; instantaneous adoption across all seats. | High implementation friction; debugging socket disconnects and service lifecycle quirks. |
| **Medium-Term (Months 1–6)** | Rock-solid stability; predictable token consumption; zero silent failures. | High throughput on cluster workloads, but intermittent ghost task incidents require constant firefighting. |
| **Long-Term (Year 1+)** | Survives every operating system update, toolchain migration, and python version bump without code rot. | High maintenance burden; protocol version skew across distributed nodes. |

---

## 4. The Synthesis & The Locked Path

### The Decision: "Embedded-First Core with Non-Blocking Bus Hooks"

We decisively **REJECT** making WWL-EAO dependent on a background daemon or network service to function. 

We **LOCK** the **Embedded-First Architecture**:
1. **Self-Contained Local Invariance:**
   - The kernel (`engine/`) and CLI (`wwl_phase/`) must execute 100% locally and synchronously. The gating harness, SQLite WAL journal, AST preflight compile, and state card files require ZERO network connectivity, ZERO open ports, and ZERO daemon processes.
2. **Pluggable Egress Hooks:**
   - The kernel provides an outbound notification hook interface (`wwl_phase/notify.py`). When a phase passes or fails, the CLI can optionally emit an un-awaited, fire-and-forget message to external buses (such as the IFCH outbox or a webhook) if configured. If the external bus is offline, unreachable, or absent, the kernel proceeds with zero delay or error.
3. **Deterministic Human-in-the-Loop Pacing:**
   - The canal lock strictly enforces that progression is step-by-step, halting after each phase delivery with the exact gate sentence and awaiting explicit continuation.

---

## 5. Inviolable Architectural Commitments

- **Lock 1:** No background daemon required. `wwl_phase` remains an embedded, executable CLI and Python library.
- **Lock 2:** SQLite WAL + Filesystem Artifacts are the single source of truth.
- **Lock 3:** In-stride AST verification runs synchronously inside the gating pipeline.
- **Lock 4:** Outbound notifications are strictly fire-and-forget side effects, never blocking prerequisites.

---

## 6. Verification & Acceptance Checklist

- [x] Phase 05 Restatement: Safe vs. bold architectural dialectic and path lock (SHOULDER_ANGELS).
- [x] Safe path evaluated with concrete trade-offs.
- [x] Bold path evaluated with real-world failure mode analysis.
- [x] Multi-horizon forecast established.
- [x] Path locked decisively on Embedded-First Core with Pluggable Bus Hooks.
- [x] Zero lazy placeholder patterns present.
- [x] Ready for gate execution and atomic publication to `Bible/WWL-BIBLE-P05-shoulder-angels.md`.
