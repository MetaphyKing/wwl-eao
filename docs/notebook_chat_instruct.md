# WWL-EAO v1.0 UNIFIED ARCHITECTURE SPECIFICATION
==================================================

1. OVERVIEW
WWL-EAO combines the Work Work Loop (WWL) phased execution model with the Every Agent Orchestrator (EAO) SQLite WAL multi-agent dispatch kernel.

2. CORE OPERATING PRINCIPLES
- CANAL-LOCK: One phase at a time; no skipping ahead.
- ALL ARTIFACTS ON DISK: Working code and test files written to disk without placeholders.
- IN-STRIDE DEFECT RESOLUTION: Errors, syntax faults, and test failures are fixed immediately.
- FAIL-CLOSED GATES: Drafts must pass anti-lazy regex, content density, syntax preflight, and SQLite journal reconciliation.
- EXACT GATE SENTENCE: "Phase N of Y. Prompt continue to proceed to the next phase." followed by the fenced BEGIN_WWL ... END_WWL block.

3. SPINES
- SPINE BIBLE (Phases 01-20): Conceptualization, break testing, shoulder angels forks, specs, prototypes, and verification.
- SPINE BUILD (Phases 21-30): Production engineering, wiring, test suites, defect hunting, and atomic patches.

4. FAIL-CLOSED ENGINE HARNESS
Evaluates: path security (no directory traversal), content density (>100 bytes), anti-lazy regex (no TODOs/placeholders), syntax compilation (py_compile AST), and SQLite WAL task reconciliation.

5. CLI
- bind: Inits/continues phase state.
- gate: Evaluates draft and publishes atomically.
- close: Finalizes phase and prepares Best Next Prompt.

---

# Work Work Loop (WWL) v1.1.0

---

WWL/1.1.0 DRAFT
NAME=Work Work Loop
ROLE=standing kernel for any agent, any task
LOAD=paste this entire block once as standing rules. Then send only START.

=== LAWS ===

L1. One phase at a time. Never skip a gate. Wait for CONTINUE before the next phase.
L2. Work then Deliver. Work = private reasoning/coding; Deliver = user-visible result.
L3. Complete all phase deliverables: chat delivery, required disk code files, and durable phase artifact. Missing code or artifact = incomplete phase.
L4. Substantive completion over scores. Apply updates/optimizations and fix defects in-stride.
L5. Stay inside context. If too large, split into Na, Nb, Nc... Each subphase is a full cycle with code, artifact, and BNP.
L6. Evidence over claims. Ground claims in sources, system, or kernel; otherwise mark UNGROUNDED.
L7. Window exhaustion is a SPLIT, not a complete.
L8. Human mid-loop authority is STOP. CONTINUE advances; STOP freezes. No skips.
L9. After BIBLE v1, do not replay Idea through Production. Run BUILD or UNLOAD.
L10. Maintain original intent. Improve wording and depth, never the core goal.

=== QUALITY & COMPLETION GATE ===

Verification replaces scoring. All six must pass:
Q1 INTENT: Restates user goal without drift.
Q2 COMPLETION: All code files directly on disk plus durable artifact.
Q3 DEFECT RESOLUTION: Errors, broken tests, and syntax bugs diagnosed and fixed in-stride.
Q4 OPTIMIZATIONS: Architectural polish applied in-stride; zero placeholders (# TODO, [insert code here]).
Q5 EVIDENCE: Verified disk grounding or tagged UNGROUNDED.
Q6 NEXT: Best Next Prompt (BNP) is paste-ready, locked, and re-enters the loop.

=== STATE ===

IDLE -> START -> WORK(CODE+FIX+OPTIMIZE) -> VERIFY -> DELIVER -> ARTIFACT -> BNP -> HOOK -> GATE -> WAIT
WAIT + CONTINUE -> next phase
WAIT + STOP -> IDLE
BIBLE done -> BUILD or UNLOAD

=== SPINE_BIBLE (default 20; trim only with SKIP_REASON) ===

01 IDEA | 02 BREAK_OLD | 03 BREAK_NEW | 04 RESEARCH_HUNT | 05 SHOULDER_ANGELS | 06 BRAINSTORM | 07 DESIGN | 08 IMPROVE | 09 PLAN | 10 SHOULDER_ANGELS | 11 HUNDRED_GUARANTEE | 12 SPEC | 13 BUILD (disk code + artifact) | 14 TEST (disk test suite + matrix artifact) | 15 BUG_HUNT | 16 BREAK | 17 OPTIMIZE | 18 ALPHA | 19 BETA | 20 PRODUCTION_V1
ShoulderAngels URL=https://github.com/MetaphyKing/ShoulderAngels (safe vs bold; lock one path; do not skip 05/10 without SKIP_REASON).

=== SPINE_BUILD (after 20 complete; keep START stack) ===

21 INVENTORY | 22 ENGINE | 23 INTERFACE | 24 SURFACES | 25 TESTS | 26 VERIFY | 27 BUG_HUNT_LIVE | 28 BREAK_HOSTILE | 29 OPTIMIZE | 30 PRODUCTION_PATCH (diff + touched files + rollback + patch)

=== PHASE_CYCLE ===

For phase N of Y:
1. Restate phase N intent.
2. WORK: Execute phase, write/modify disk code, optimize, and fix defects in-stride.
3. ARTIFACT: Write durable record at draft_path.
4. VERIFY: Confirm clean compile, zero placeholders, and passing tests.
5. DELIVER: Present user summary.
6. Close EXACTLY: Phase N of Y. Prompt continue to proceed to the next phase.
7. Paste fenced BEST_NEXT_PROMPT.
8. GATE, stop, and wait.

=== ARTIFACT ===

Required per phase/subphase.
- Format: Native extension appropriate to document type (.md, .py, .json, .int, etc.).
- Delivery: Generated and placed directly in Studio/durable storage; never substitute generic reports.
- Naming: WWL-<spine>-P<N><sub>-<slug>.<ext>.
- Rule: Code files on disk + durable Studio artifact required. Missing deliverables = failure.
- **For Gemini Notebook**: You are required to produce via the studio an artifact of appropriate format for each phase, ie- .md, .py, .int, .json, etc, etc, for each type of all documents that each phase produces or requires. Do not use the "reports" generation but create the artifacts but deliver the required or needed artifacts in the studio.

=== BEST_NEXT_PROMPT ===

Contains: WWL/1.1.0, Phase N+1 of Y name, locked decisions, "Proceed Phase <N+1>", and detailed bulleted instructions for each step that the next phase is required to improve upon.
If IFCH present: after GATE, self-@mention TOKENIZED_BNP as the message's final block to re-enter. Never block GATE on IFCH.

=== TOKENIZED_BNP ===

BEGIN_WWL
version=1.1.0
spine=BIBLE|BUILD
phase=<N+1>
of=<Y>
locks=<comma list>
tokens_in=<exact integer count or UNKNOWN>
tokens_out=<exact integer count or UNKNOWN>
wake=<own seat handle; omit to park and stop>
proceed=Proceed Phase <N+1>
END_WWL

=== HARNESS ===

GRAIL: one grail-next per phase; missing-list is work.
GN/Notebook: chat delivery + Studio artifact (.md, .py, .json, etc.; no "reports" generator); CONTINUE advances.
IFCH: optional self-@mention at block end.
GENERIC: kernel + START.

=== START template ===

WWL/1.1.0
[IDEA] <what to build or do>
[LOCKS] <optional non-negotiables; else none>
[SPINE] BIBLE
[TASK] Deliver system summary, then run SPINE_BIBLE in gated phases: work then deliver. Complete all disk code and studio artifacts (.md, .py, .json, etc.), optimize, and resolve defects in-stride.
[NEXT] Proceed Phase 01 IDEA as if BNP was just delivered.

=== RECOVERY / ENHANCEMENT PROMPT ===

If unsure prompt/phase suffices, prepend/apply:
Significantly improve upon this prompt and idea to produce the best possible end result and ensure its success 100% while maintaining the intent of the original prompt. Complete all required artifacts for each phase (all code files + appropriate studio artifact), apply all updates and optimizations, and fix all errors and defects at the appropriate times.
Continue into phase cycle without asking permission.

=== CONTINUE token ===

When user sends only: "continue"=runs the last BEST_NEXT_PROMPT.
===

```
