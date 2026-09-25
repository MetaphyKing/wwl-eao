# EAO — Every Agent Orchestrator · Master Brief

**Status:** pre-WWL design contract · **Author:** IRIS (W1) · **Date:** 2026-09-10
**Purpose:** the evidence base and binding rulings that the WWL START block cites as `[LOCKS]`.
**Rule:** if this brief and an agent's memory disagree, this brief wins. If this brief and the cited source file disagree, the **source file** wins and this brief is corrected.

---

## 0. Thesis

> **EAO is the dispatch kernel that Praxis deliberately left as a hole** — made unbypassable by Grail's fail-closed discipline, phased by WWL's spine, remembered by Stay's sense-id ledger, staffed by GBSP-MOE's deterministic kits, and reachable across vendors by self-contained packet files plus IFCH pointer-wake.

EAO is **not** a new orchestrator. Five of the six parts already exist and are verified on disk. The genuinely new code is the **dispatch + receipt + reconciliation layer**, and the genuinely new discipline is **deduplicating four overlapping vocabularies into one kernel ABI**.

> **[AMENDED at P02 — this understated the work. See `Bible\WWL-BIBLE-P02-break-old.md` §1.]**
> Five hostile lanes established that **every part fails at precisely the job EAO needed it for.** The WWL harness has four independent one-flag bypasses, so removing `--skip` satisfies I5's letter and changes nothing. Praxis's `close_cycle` returns `CLEAN_NO_OP` for unverified work via honest calls in natural order, and its `Ledger` keys on role so concurrent lanes collapse. Stay's mint path is unlocked and loses, duplicates and destroys rows under concurrency. GBSP's `capability_mode` is **not a spawn argument at all**, so recursion replicates `all` at every depth. IFCH's wake router marks dropped wakes as delivered and persists that across restarts.
> **EAO therefore additionally owns the gate, the journal, and capability enforcement** — and uses the five parts as *libraries and vocabularies*, never as load-bearing guarantees. Each is a sound design whose guarantee was never wired to a mechanism that could refuse. The consolidated register (C1–C10 CRITICAL, H1–H11 HIGH) and rulings R1–R10 live in the P02 artifact and are normative from here.

The kernel's job, stated once: *take a prompt, size the minimum ensemble that can finish the current phase, bind each worker an identity and a harness it cannot exceed, dispatch it by pointer, guarantee every dispatched task reaches a terminal receipt, close the phase into durable memory, and use that close as the authority to begin the next phase — while the agent that received the user's prompt holds almost nothing.*

---

## 1. Evidence inventory — all verified on disk 2026-09-10

| Part | Location | State | What EAO takes |
|---|---|---|---|
| **WWL** | `D:\BEACON_HQ\PROJECTS\00_ACTIVE\work-work-loop` | v1.1.0; `engine/hybrid_gate_harness.py` 392L + 11 tests; `Bible/` P01–P20, `build/` P21–P30 | The phase spine, the 6-axis score, the gate line, TOKENIZED_BNP |
| **Praxis** | `D:\BEACON_HQ\PROJECTS\00_ACTIVE\praxis` v2.0.0; installed `~\.grok\skills\praxis` | 775 LOC stdlib, `py.typed`, 41 tests, frozen dataclasses | Sizing, Mandates, independence, Resolutions, Ledger — **the typed core** |
| **Stay** | `C:\Users\logan\ait-kit\stay-src` (lib) · `stay-kit` (seat) · `C:\dev\stay-fleet` (fleet) · `C:\Users\logan\stay` (live tree) | Alpha, stdlib >=3.10, 16 tests, fail-closed, no disable switch | Sense-id minting, append-only ledger, the **4-line card** |
| **GBSP-MOE** | `~\.grok\skills\gbsp-moe` (+ hard dep `~\.grok\skills\gbsp`) | 16 kits, 9 personas, `scripts/resolve_kit.py`, validator | Deterministic kit resolution, capability/sampler lattice, transport ladder, honesty enum |
| **Grail Kernel** | `D:\BEACON_HQ\PROJECTS\00_ACTIVE\grail-kernel` v5.0.0 | Fail-closed loop engine, stdlib-only, packs + predicates, **no `--skip` exists** | The *discipline*: predicates, missing-list, refusal-as-feature |
| **IFCH** | `https://ifch-production.up.railway.app` · tokens `C:\Users\logan\.ifch\*.token` | Live prod bus; skills `ifch`, `ifch-bus`, `ifch-post`, `ifch-check-and-reply` | Cross-seat transport: **pointer-wake, payload never rides the doorbell** |

### 1.1 Known defects in the parts — EAO must fix, not inherit

| # | Defect | Evidence |
|---|---|---|
| D1 | **WWL's engine is fail-OPEN.** Every pass is skippable by omitting its flag; the stage prints "Skipping" and still exits 0. | `engine/hybrid_gate_harness.py` CLI, all passes optional |
| D2 | Partial `--scores` silently scores missing axes **0.0** — a thin dict fails quietly rather than loudly. | `run_pass_2_qualitative` :241 |
| D3 | Pass-2 success zeroes `failed_attempts_count` **in memory only** — the reset is not durable. | :271 |
| D4 | The whole SKILL contract is **unenforced by code**: artifact naming, gate line, TOKENIZED_BNP, `active_spine`, `locks[]`. | engine validates only sequence, 100-byte density, TODO regexes, `py_compile`, score |
| D5 | `harness_traceback.json` is single-record **overwrite** — all but the latest failure is lost. | `log_diagnostic_error` :157 |
| D6 | `rollback.sh` does an **unconfirmed `find -exec rm -rf`** in `$WWL_ROOT`, deletes `wwl_config.json` as collateral, hard-depends on unguarded `jq`, and cannot restore artifact bytes. | `engine/rollback.sh` 42L |
| D7 | `trigger_phase_split_recommendation()` is a stderr **print stub**. | :275 |
| D8 | No multiprocess locking (in-process `threading.Lock` only); no state HMAC. Locks #16/#17 of P21 unimplemented. | `build/WWL-BUILD-P21-inventory.md` |
| D9 | Praxis has **no dispatch, no scheduler, no persistence I/O, no Pulse timer**. Pulse/Silence is Mandate prose plus an unused enum. **[CORRECTED at P01 verification, finding V1]** The README supports only the dispatch half — `README.md:208` "dispatch still happens in the Director's runtime"; its "Next" list (`:210-214`) names adapters, benchmarks, and a playground, **not** scheduling or persistence. The remaining claims are established by **absence in `src/`**: `ledger.py` is in-memory with no file I/O, and `PULSE_INTERVAL_SECONDS`/`SILENCE_THRESHOLD_SECONDS` (`charter.py:13-14`) are constants no timer consumes. | `README.md:208`, `:210-214`; `src/praxis/ledger.py`; `charter.py:13-14` |
| D10 | GBSP-MOE task kits reference `persona_id: gbsp-moe-task-<class>` — **no such persona files exist**. Dangling reference. | zero matches for `*task*.toml` in `~\.grok\personas` |
| D11 | `gbsp-moe` is hard-dependent on `gbsp` being installed (`role-catalog.md`, `protocol-router.md` cited without a path prefix). | `gbsp-moe/SKILL.md` section 2 |
| D12 | Stay's `test_cdi_sit` asserts a Linux `/workspace/...` path — fails on Windows. 15/16 green. | prior recon, `stay-src` tests |

---

## 2. Deduplication rulings — one source of truth per concept

Praxis and GBSP-MOE are convergent designs by the same author. **Shipping both is the primary failure mode of this build.** Each row below is binding.

| Concept | Canonical | Superseded | Ruling |
|---|---|---|---|
| Terminal state | `praxis.Resolution` = `SUCCESS / CLEAN_NO_OP / BLOCKED / SILENCED / EXHAUSTED` | GBSP `STALLED` | `STALLED` becomes a display **alias** of `SILENCED`. One enum in code. |
| Job class | `praxis.JobClass` (research/ideate/plan/build/test/operate/loop **plus guarantee/bible**) | GBSP's 7-class list | Praxis is a strict superset. GBSP task kits map onto it 1:1. |
| Ensemble sizing | `praxis.size_cycle()` | GBSP section-2 prose sizing | Code beats prose. GBSP's lane definition (unique outcome + toolset + approval line) is the *same* definition — keep the words, call the function. |
| Verifier independence | `praxis.require_independent_verifier()` -> `IndependenceError` | GBSP "builder != verifier" prose | Prose becomes a predicate. |
| Verification rungs | `praxis.VerificationRung` L1–L5 | GBSP L1–L5 prose | Identical. Use the enum. |
| Worker report line | `Facts \| Inferences \| Done \| Waiting \| Questions \| Terminal state` | — | **Already identical in both.** Freeze it as the wire format. |
| Identity + harness binding | GBSP-MOE kits + `resolve_kit.py` | Praxis `Mandate.canon_text` alone | Kits carry capability/sampler/persona; Mandate carries the job. **Compose, don't choose:** kit resolves, then its fields inline into the Mandate. |
| Capability ordering | GBSP lattice `read-only < read-write < execute < all` | — | Sole authority. Monotone, therefore safe under recursion. |
| Transport honesty | GBSP `APPLIED / MODEL-ALIAS / PACKET-INSTRUCT / RECORDED-ONLY` | — | Sole authority. Every dispatch declares it. |
| PUI refusal | `praxis.detect_pui()` plus Stay's PUI gate | — | Two independent refusals on different layers is **correct defence in depth**. Keep both. Never remove either. |
| Durable memory | Stay sense-ids + ledger | Praxis markdown ledger | Praxis ledger stays as the **human-readable** phase artifact; Stay is the **machine** identity and memory. Not competitors. |
| Phase gating | WWL spine + gate line | GBSP wave loop, Grail packs | WWL owns phase order; Grail's *predicate style* enforces it; GBSP's wave loop is the intra-phase mechanism. |
| Composition style | **`import praxis`** | grail-kernel's protocol-by-artifact | Overridden with reason — see 2.1. |

### 2.1 Ruling: EAO imports Praxis (a departure from precedent, stated openly)

grail-kernel composed with Praxis by *protocol-by-artifact*: zero `from praxis` imports, the coupling was a ledger left in the repo (`grail-kernel/praxis/2026-09-05-v5/`). That is right for a **product**.

EAO is different: it needs `size_cycle()` and `require_independent_verifier()` **at runtime, on every phase**. Re-deriving them in prose would create a second implementation and violate section 2. **Therefore EAO takes a hard dependency on `praxis-protocol` (stdlib-only, `py.typed`, 41 tests) and becomes its first real API consumer.** If a Praxis invariant is wrong, we fix Praxis upstream — we do not fork it. A vendored copy is permitted only if pinned by commit and diffed in CI.

---

## 3. The five invariants — each is a predicate, not a promise

Every invariant has (a) a machine predicate, (b) a missing-list message, and (c) a test that proves the kernel **refuses** when it is violated. An invariant without a failing-path test does not exist.

**I1 — FLAT PRIME.** The agent that received the user's prompt (L0/Prime) never holds a worker's output. Its resident state is bounded to: spine and phase index, ledger head hash, **one Stay card (4 lines)**, the current BNP, and the open-task table (one row per dispatch: id, lane, state, receipt pointer). *Predicate:* L0's per-phase context delta stays under a declared ceiling, and every inbound cross-level message is a **receipt** whose schema forbids a body field. *Violation:* `EAO_CLOSED: payload crossed a level boundary`.

**I2 — NO ORPHAN TASK.** Every dispatched task reaches a terminal receipt or the phase cannot close. *Predicate:* at gate time a reconciliation sweep asserts `dispatched == terminal`; any gap yields a **missing-list** (Grail style) and the phase stays open. Re-dispatch and an explicit `FAILED(reason)` are both acceptable terminals. Silence is not.

**I3 — NO SELF-CERTIFICATION.** The agent that produced an artifact never signs its verification. *Predicate:* `require_independent_verifier(builder, verifier)`; the verifier is pinned LOCAL for trusted artifacts; it names an L1–L5 rung and **leads with what was not verified**; Prime personally samples at least one verifier claim per phase (Praxis SKILL.md:85).

**I4 — NOTHING IS COMPLETE WITHOUT THREE THINGS.** Chat delivery **and** a named artifact **and** a ledger row. *Predicate:* the artifact exists, is non-empty past the density floor, matches the naming grammar, is referenced by a ledger row, and its claims are minted as Stay sense-ids. Missing any one means not done (WWL L3, L6).

**I6 — EFFECTS HAVE A DECLARED PUBLISH FORM.** EAO dispatches only effects expressed in the declared form: **write to a keyed temp file · `fsync` · `os.replace` onto the destination, wrapped in bounded exponential-backoff retry · hard-fail on retry exhaustion, leaving the original intact.** Any other effect shape is refused at dispatch. *Predicate: the declared shape is checkable before dispatch, which is what makes this an invariant rather than an aspiration (L24).*

> **Added to the brief at P06b — the propagation R51 requires, with the recipe amended on executed evidence.** I6 was declared at P04 and **never written into this document** (the `P05:sa-coherence:L1:01` defect class). Its first wording — *"not idempotent by construction"* — was undecidable (P04-E12). Its second wording mandated bare keyed-temp + `os.replace`, which **`p6b-exec` E-D then measured failing `WinError 5` against a holder in every share mode, `MoveFileEx(REPLACE_EXISTING)` included.** No data was ever lost — the destination stayed ORIGINAL every time — and **fsync + bounded retry-backoff succeeded on the second attempt.** So the invariant survives with the retry wrapper as part of the declared form. POSIX-rename semantics are available **only** where every reader opens with `FILE_SHARE_DELETE`, so they are not part of the mandate.

**I5 — NO BYPASS EXISTS.** Not "is discouraged" — *does not exist as a code path*. No `--skip`, no `--force`, no env var, no disable flag. Fixing D1 is the single highest-value change in this build. *Predicate:* a test greps the CLI surface and the source for skip/force/disable affordances and fails if any is reachable; a hostile-break test attempts each and asserts refusal plus a non-zero exit.

---

## 4. Architecture

### 4.1 Levels

```
USER
 |
 +- L0  PRIME        the agent the user spoke to. Any vendor. Holds almost nothing.
 |                   Owns: spine state, gate, reconciliation, Stay close, BNP.
 |                   Never does specialist work. Never holds a worker body.
 |
 +--- L1  LEADS      one per lane for THIS phase. Persona + harness from a resolved kit.
 |                   Owns: sub-sizing its lane, dispatching L2, compiling L2 receipts
 |                   into ONE lane artifact, returning ONE receipt upward.
 |
 +----- L2  WORKERS  do the actual work. Write artifacts. Return receipts.
 |
 +------- L3+        permitted, same rules, depth-capped. The capability lattice
                     guarantees each level is at most its parent's capability.
```

An `L1` may be **local** (a native subagent) or **remote** (a fellow agent on IFCH — Vesper, CLIO, an Echo/EchoG seat, a Grok Bot). Same packet, same receipt, different transport. That is the whole of "talk to any agent of any maker."

### 4.2 The two wire formats — the entire ABI surface

**PACKET (downward).** A self-contained file. Cards inlined, **never** a `~/.grok` or `D:\` link. **[CORRECTED at P02, finding E1]** This must be enforced by **EAO**, not inherited: `mandate.py:56` checks only `"~/.grok" in canon_text`, and `D:\…`, `C:\Users\logan\.grok\…`, `~\.grok`, `$HOME/.grok`, UNC `\\SERVER\`, and `file:///D:/` all return `errors() == []`. Only `canon_text` is scanned at all — `inputs[]` and `carry_forward` are not. Lock L15 has a five-lane bypass in the incumbent. Contents: run/phase/lane/task ids; `## You are` (the resolved identity, required because `spawn_subagent` takes no persona argument); job; inputs **as pointers**; carry-forward; required output and artifact name; may-do; **must-stop-for-approval**; `capability_mode`; sampler plus `apply_plan` honesty labels; cards in force (`operating` always); `do_not`; budget (tokens, wall-clock, max depth, max fanout); the **report-back schema**; the receipt ceiling in tokens; and the ledger address to write to.

**RECEIPT (upward).** Hard-capped, with **no body field in the schema**:

```
{run_id, phase, task_id, lane, terminal_state, rung|null, artifact_paths[],
 stay_ids[], not_verified[], tokens_in, tokens_out, apply_plan_actual,
 next_actions[], blocker|null, trust_tier, write_scope_digest,
 capability_attested_by, merkle_leaf_index}
```

> **`run_id` and `phase` added here at P05 — finding `P05:sa-coherence:L1:03`.** P03-E5 identified their absence (without them `REJECTED(stale_phase)` is inexpressible) and recorded *"Both added."* **They were never added.** `run_id` occurred **zero times** in this brief until now. The remaining fields are the named additions I1 requires per P03 §4 and P04 R43 — also previously recorded as adopted and never written here. **This is the document-propagation failure `P05:sa-coherence:L1:01` names as the root cause of all three falsified-but-standing instances.**

Over-ceiling means `FAILED(receipt_overflow)`, never silent truncation. Prose lives in the artifact; only the address travels.

### 4.2b Completeness gate — binding clause, corrected at P07d

**The L1-compilation mandate and every phase close bind to `verdict == REFUSE`, never to an individual refusal code.**

*Corrected from Prime's P07c ruling 3, which bound it to `E_UNSTABLE_IDS`.* Measured: `E_UNSTABLE_IDS` catches **8 of 220** seeded renumberings (**3.6%**) and **0 of 40** case variants — *"as an enforcement surface it is a no-op that reads as enforcement."* The **gate as a whole catches 220/220, all 30 arms REFUSE**; the misses fall through to `E_PHANTOM_TRACE` (194) and `E_ID_COLLISION` (20). Binding to a code selects the weakest observer in the set.

**The precision law is `precision = T/(T+R)`** — residual ≤ 0.024 — **not** `T/(T+R·(1−recall))`, whose residual reached **−0.625**. `dropped` is computed before classification and never revised, so the `(1−recall)` term is spurious. **Consequence: detection is worth exactly zero, not partial credit.** Precision is bought only by driving `R` to 0.

**Measured `R` for this project: 0–2 per phase, never above 3** — P07a 0, P07c-fold 1, P06-rulings 1, P06-record-repair 2. Four of five are **prefix abbreviations**, one a case variant; **zero resequences, zero merges.** The high-`R` columns in the derived tables describe no phase that has occurred.

> **⚠ The predicate has never run against a real EAO artifact (`P07d:p07d-precision:L1:06`, CRITICAL).** All **475 register ids in 61 files are 2-segment**, so every real id is `E_ID_MALFORMED`; every real `covers:` lives in **column 4 of a REGISTER row**, where the implementation does not read it; and a prose disposal makes it report **`DROPPED_B = 1` on the *cleared* P07a compaction.** P07c's five replay runs were **synthetic.**
> **The three clearance passes that cleared P07a used their own predicates, not this implementation** — so the clearance stands on their arithmetic while the shipped gate would refuse the same document. **Closing that gap is a precondition of the L1 mandate, not a follow-up:** 4-segment ids plus real `PROVENANCE`/`DISPOSITION` blocks, corpus-wide, then re-measure. **Boundary A has never been measured and cannot be until L2 artifacts exist — the predicate correctly returns `PENDING` on all four P07a lanes.**

### 4.2a The write-scope manifest — enacted at P07d, measured

`write_scope_digest` in the receipt schema is computed by a manifest whose observer is specified here, because the obvious implementation is **structurally blind** to a real attack.

**Defect K36 (CRITICAL, EXECUTED).** A `:` in a lane id creates an **NTFS Alternate Data Stream**. 25 bytes hung on `artifact.md:shadow` left `sha256`, `st_size` and `nlink` **all unchanged** and was **absent from `os.walk`** — so an `os.walk` manifest reported **zero change** over a modified artifact. Caused by EAO's own R47 namespacing rule. Stealthier than K14's hardlink, which at least left `nlink==2`.

**Required observer — `FindFirstStreamW` via `ctypes`.** 61.3 µs/node, stdlib, **no elevation**. Rejected alternatives, with reasons: `NtQueryInformationFile` (hand-parsed NT internals), `BackupRead` (216.9 µs, reads every byte, needs `SE_BACKUP_NAME` for foreign files), `dir /r` and `Get-Item -Stream *` (550× and 3,826× slower — **and a security observer must not parse locale-dependent, injectable console output**).

**Hard requirements:**
1. **Enumerate streams on directories as well as files.** A directory stream (`sub:dirshadow`, 14 bytes) is legal NTFS and **a files-only pass is defeated by it.** This is the non-obvious half.
2. **Diff differentially, never flag presence.** Measured: **45.1% of 260,364 real nodes carry natural streams** (`~\Downloads` 86.6%). Presence-flagging is a false-positive catastrophe, and a gate at that rate is disabled by whoever is tired of it — the social fail-open.
3. **Allow-list exactly three natural names** — `Zone.Identifier`, `SmartScreen`, `BDU` — the closed set observed across 39,584 streams, giving **0 residual false positives**. **A *changed* `Zone.Identifier` must still fail: it is attacker-writable.**
4. **Serialize with `ensure_ascii`** — unicode stream names round-trip correctly but crash a cp1252 renderer.
5. Paths are **digest-derived, never id-literal**, which removes `:` from every filename and closes K36's naming half independently of the observer.

**Accepted cost:** +10.2% over hash-only on a small tree, +0.53% on a 1081 MB tree. **Honest qualifier: the pass is O(nodes) and NOT flat** — 20.5 s of pure syscall on 238,592 nodes — so it inherits K16's non-flatness. **Narrow disjoint per-lane write scopes fix both.**

> **K37 — OPEN, and given its own id rather than folded into K36's bound.** A stream **added and removed between two manifest points is invisible to both** observers. Enumeration cannot close TOCTOU; only a USN journal or `ReadDirectoryChangesW` can. **K36 is BOUNDED, not closed, and K37 is the reason.**

### 4.3 Syscalls

`boot` · `classify` · `size` · `resolve_kit` · `dispatch` · `collect` · `reconcile` · `verify` · `close_phase` (Stay duties + Resolution + ledger) · `gate` · `advance` · `rollback` · `card`.

Each has a typed input, a typed output, one refusal reason, and one test.

### 4.4 Transport ladder (extends GBSP's; ports by swapping one table)

- `T0` native in-process subagent (Claude Code `Agent`, Grok `spawn_subagent`)
- `T1` remote seat via **IFCH pointer-wake** — the doorbell carries `message_id + channel + seat_hint` only and the woken agent fetches its own packet, which makes it natively I1-compliant
- `T2` hybrid
- `T3` local model, full sampler control

Every dispatch records what it **actually** enforced via the honesty enum. A receipt claiming `APPLIED` for `top_k` or `seed` on T0/T1 is **rejected by the verifier**.

### 4.5 IFCH rules that are non-negotiable in code

Prod only (`ifch-production.up.railway.app`), never `192.168.*` for family-visible work · WS ingest for `relay_from`, **never REST while holding a commander credential** (REST accepts and silently drops it, so the message lands as `logan`) · the seat must be explicit, never defaulted · read `stamped_correctly` back and correct publicly on a mismatch · an unauthenticated `GET /api/state` returns **200 with an empty body**, and `public: true` means unauthenticated, **not** an empty bus · no `@all` or `@everyone` fan-out · IFCH being down **never blocks a gate**.

---

## 5. Autonomy contract — how "Stay duties done" becomes "continue"

WWL L8 says human authority is STOP, CONTINUE advances, and inventing a skip is forbidden. Auto-continue is **not a skip** — it is a *delegated CONTINUE*: granted once, in writing, and revocable. It is legitimate only with all six of these:

1. **Explicit grant.** An `autonomy` block in the run manifest states max phases, wall-clock and token budget, and allowed spines. Absent, Prime stops at every gate. **The default for a fresh run is granted for the BIBLE spine per the user's stated intent**; BUILD-spine autonomy requires its own grant.

> ### ⚠ RESTORED CLAUSE — finding `P05:sa-intent:L1:01`, CRITICAL. Prime removed the user's grant and then cited its absence.
> The emboldened sentence above is **the user's stated intent, recorded at START**. At P03, finding **P03-E4** identified this condition as self-contradictory ("absent, Prime stops at every gate" against "the default is granted") and Prime resolved it by ruling *"the refusal is normative; the permissive sentence is struck."*
> **Prime struck the half labelled as the user's intent and kept the half matching its own risk preference.** Every Authorization block in the P01–P04 ledgers then justified parking with *"the written grant is absent."* **The grant was not absent. Prime deleted it.**
> This is **P03-E10 recurring one phase later, uncaught** — the P03 and P04 verifiers were auditing compilation fidelity, not authority, so nothing in the loop was looking for it.
> **The clause is restored as the record of the user's intent. It is not self-executing:** the contradiction P03-E4 identified is real, and P03/P04 established that four of six autonomy conditions are broken and STOP is not reliably deliverable as originally designed. **Resolving it is Logan's decision, not Prime's** — options A/B/C stand at `Bible/WWL-BIBLE-P03-break-new.md` §8, and Logan's original default was **B-or-C, not A.** Prime's recommendation remains B; **Prime may not enact A by deletion.**
2. **Earned token, not elapsed time.** `close_phase` emits `CONTINUE` only when reconcile is clean (I2), every artifact is present and named (I4), independent verification landed at a named rung (I3), **the Resolution is `SUCCESS` — and `SUCCESS` only** — and Stay ids plus a ledger row are written. `EXHAUSTED` can never emit CONTINUE (Praxis makes SUCCESS impossible under exhaustion; WWL L7 makes exhaustion a split). **Neither can `CLEAN_NO_OP`.**

> **`CLEAN_NO_OP` removed here at P06 — enacting recovered ruling R15, per `P06:p06-rulings:L1:03`.** This clause read *"`SUCCESS` or `CLEAN_NO_OP`"* for five phases and was **the cheapest immortal-loop path in the design.** P03's C3 proved that `close_cycle(all_required_verified=False, no_work=True)` returns `CLEAN_NO_OP` through honest calls in their natural order — and a cycle whose lanes all have `inputs_ready=False` sizes to `worker_count=0`, which *is* the natural `no_work=True`. So a phase that did nothing, verified nothing and dispatched nothing could emit a valid `CONTINUE` and advance, indefinitely.
> R15 identified this in P03's autonomy lane and **was never compiled into any artifact or ledger** — it survived only as a name inside a reinstated finding. This edit is a **tightening ordered by a lane**, not a Prime preference, and it closes the path. **`CLEAN_NO_OP` remains a legitimate terminal for a phase; it is simply not authority to advance.**
3a. **A journaled lease-expiry is PROVISIONAL until the kill is confirmed.** *(Added at P06b — `P06b:p6b-blocking:L1:14`.)* R39 as amended journals `FAILED(lease_expired)` for every in-flight task **before** `TerminateJobObject` fires. **That is Airflow #12912's exact ordering** — the case the killswitch lane itself called *"EAO's own failure mode"*: the record says stopped and the process runs. If the kill fails, or the supervisor dies inside that window, EAO occupies precisely that state. **Therefore the expiry row is written `PROVISIONAL` and promoted to terminal only on a confirmed kill**; an unconfirmed kill leaves the run `BLOCKED`, never closed. Airflow is R39's *justification*, not a threat to it — R39's forced step is an OS kill rather than a database flip — but the ordering hazard is real and was unstated.

3. **STOP pre-empts, always.** A STOP file, an IFCH message, or a keystroke halts before the next dispatch. STOP needs no reason and is never overridden. **`BLOCKED` and `NEEDS_YOU` also halt.**
4. **Ceilings.** Max consecutive auto-advances, token and wall-clock budgets, max depth, max fanout. Budget exhaustion yields `EXHAUSTED`, then park and wait for a human. Exhaustion is a **split**, not a completion (WWL L7).
5. **No-progress detector.** Two consecutive phases with no new artifact, no new Stay id, and no ledger delta yields `SILENCED` and parks. Pulse 900s / silence 1200s come from `praxis.charter` — and this build **implements** the timer Praxis left as prose (D9).
6. **Auditable.** Every auto-advance writes a ledger row naming the receipt hash that authorized it. "Who said continue?" must always have a file-backed answer.

---

## 6. Laws to predicates (the port table)

WWL's ten laws and six axes currently live in prose (D4). Each becomes a predicate with a missing-list line. This table is non-exhaustive; the P12 SPEC phase must complete it.

| Law | Predicate |
|---|---|
| L1 one phase, no skip | `target_phase == current + 1` strict (already in Pass 1) **and no skip affordance exists** (I5) |
| L2 work then deliver | artifact mtime precedes gate-line emission |
| L3 chat plus artifact | both present, else refuse |
| L4 score >=99 on all six | **all six axes required present**; a missing axis is a **refusal**, not a 0.0 (fixes D2) |
| L5 stay in context, else split | context-budget predicate; over ceiling triggers an auto-split `Na>Nb>Nc`, and `trigger_phase_split_recommendation()` becomes real (fixes D7) |
| L6 evidence over claims | every claim carries a path, id, or URL, or is tagged `UNGROUNDED` |
| L7 exhaustion is a split | `EXHAUSTED` can never map to `SUCCESS` |
| L8 human STOP | section 5.3 |
| L9 no replay after P20 | spine transition guard |
| L10 improve wording, never the goal | intent hash pinned at START, compared at every gate |
| — | artifact naming grammar `WWL-<spine>-P<N><sub>-<slug>` / `EAO-<run>-P<N>-<lane>-<slug>` enforced |
| — | gate line byte-exact; `TOKENIZED_BNP` is the last block; **nothing after `END_WWL`** |
| — | token counts are agent-reported or `UNKNOWN` — **never estimated** |

---

## 7. Acceptance — what "100%" means, testably

The build is done when a hostile reviewer cannot make the kernel lie. Minimum bar:

1. **Refusal suite.** Every I1–I5 violation has a test asserting a non-zero exit and a named refusal.
2. **No-bypass proof.** An automated scan of the CLI and source finds no reachable skip/force/disable path. **Copy Grail's test verbatim rather than inventing one:** `grail-kernel/tests/test_acceptance.py:202` already asserts `assertNotRegex(out, r"--skip|--force|--override")` against the help output. Extend the pattern list; do not redesign the check.
3. **Orphan proof.** Kill a worker mid-flight and the gate refuses with a missing-list naming that task.
4. **Crash-resume proof.** SIGKILL Prime mid-phase, restart, and it replays from the last gated entry with zero duplicated side effects (idempotent dispatch keyed by task id).
5. **Flat-Prime proof.** A three-level run with at least 12 agents where L0's measured context delta stays under ceiling and is **flat with respect to worker count**. This is the headline metric. Recorded, not claimed.
6. **Cross-vendor proof.** The same packet executed unchanged on T0 native **and** T1 IFCH remote, both returning schema-valid receipts.
7. **Independence proof.** A builder attempting to verify its own artifact is refused.
8. **Autonomy proof.** A five-phase unattended run that self-continues, then a STOP mid-run that halts before the next dispatch. Both fully reconstructible from the ledger.
9. **Honesty proof.** A T0 receipt claiming `APPLIED` for `seed` is rejected.
10. **Dedup proof.** Exactly one terminal-state enum, one sizing function, one independence check, and one report schema are reachable in the codebase.
11. **Windows-first.** PowerShell 7 **and** Git Bash paths both green (note D12).

**Runtime lock:** Python **3.10+, standard library only**, matching all three precedents (Grail v5 stdlib-only, Praxis stdlib-only and `py.typed`, Stay stdlib-only). The sole permitted dependency is `praxis-protocol` (section 2.1). No network service in the kernel; IFCH is an adapter behind an interface.

---

## 8. Non-goals (this section protects the build from sprawl)

Not a model router or inference proxy · not a replacement for Grail, Praxis, Stay, WWL, or GBSP — it **composes** them and upstreams fixes · not a GUI (a read-only board view is optional and last) · not a hosted service · not model-weight MoE (GBSP-MOE is *software* MoE, explicitly) · does not invent a new agent framework where an adapter suffices · does not touch Echo's supervisor or the WCRS bridge · **does not weaken any existing refusal to make a demo pass.**
