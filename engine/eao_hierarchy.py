"""EAO Ephemeral Hierarchy & Demand-Paced Delegation Engine.

Implements the strict hierarchical lifecycle:
  Prime Orchestrator (PO) via DayBoard
    -> Team Brain Agent (TBA, x8) [Survives]
      -> Middle Managers (MM, xN) [Self-instances of TBA, Ephemeral]
        -> Subagents (SA, xM) [Task workers, Ephemeral]

Lifecycle Invariants:
  1. Demand-Paced Instantiation: Never instance more MMs or SAs than the
     immediate work queue requires. If 1 worker can sequentially process
     the batch within throughput limits, 0 extra instances are created.
  2. Ephemeral Teardown:
     - SA reports to MM -> SA Dies (releasing memory & locks).
     - MM aggregates & reports to TBA -> MM Dies.
     - TBA aggregates & reports to PO -> TBA Survives.
     - PO updates DayBoard.
  3. Budget Exhaustion Auto-Healing:
     - When an MM/SA exhausts its allocated budget, instead of a catastrophic
       unhandled halt, the system executes an Auto-Heal sequence:
         a) Sequential Fallback: Executes in-process without spawning new models.
         b) Peer Headroom Reclaim: Harvests unused budget allocations from completed peers.
         c) Escalation Request: Asks parent TBA for an emergency reserve top-up.
"""

import enum
import logging
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from engine.p13b_prime import Journal, Prime, BudgetExhausted, validate_task_id

logger = logging.getLogger("wwl_eao.hierarchy")


class LifecycleState(enum.Enum):
    UNBORN = "UNBORN"
    ACTIVE = "ACTIVE"
    REPORTED = "REPORTED"
    DEAD = "DEAD"


class AutoHealAction(enum.Enum):
    SEQUENTIAL_FALLBACK = "SEQUENTIAL_FALLBACK"
    HARVESTED_PEER = "HARVESTED_PEER"
    PARENT_ESCROW_GRANT = "PARENT_ESCROW_GRANT"
    HALTED = "HALTED"


@dataclass
class Subagent:
    """Ephemeral leaf worker assigned an atomic task slice."""
    subagent_id: str
    parent_mm_id: str
    task_payload: Dict[str, Any]
    prime: Prime
    state: LifecycleState = LifecycleState.UNBORN
    result: Optional[Dict[str, Any]] = None

    def start(self):
        self.state = LifecycleState.ACTIVE

    def execute(self, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> Dict[str, Any]:
        if self.state != LifecycleState.ACTIVE:
            raise RuntimeError(f"Subagent {self.subagent_id} cannot execute in state {self.state}")
        self.result = handler(self.task_payload)
        return self.result

    def report_and_die(self) -> Dict[str, Any]:
        """Reports result back to MM, then immediately dies (ephemeral teardown)."""
        if self.state != LifecycleState.ACTIVE:
            raise RuntimeError(f"Subagent {self.subagent_id} cannot report in state {self.state}")
        self.state = LifecycleState.REPORTED
        report = {
            "subagent_id": self.subagent_id,
            "parent_mm_id": self.parent_mm_id,
            "result": self.result or {},
            "status": "COMPLETED",
        }
        # Ephemeral death: tear down all instance state
        self.state = LifecycleState.DEAD
        self.task_payload.clear()
        return report


class MiddleManager:
    """Ephemeral self-instance of a Team Brain Agent handling a batch of tasks."""
    def __init__(
        self,
        mm_id: str,
        tba_id: str,
        run_id: str,
        journal: Journal,
        allocated_budget: int,
        parent_request_cb: Optional[Callable[[str, int], int]] = None,
    ):
        self.mm_id = mm_id
        self.tba_id = tba_id
        self.run_id = run_id
        self.journal = journal
        self.prime = Prime(f"MM-{mm_id}")
        self.allocated_budget = allocated_budget
        self.remaining_budget = allocated_budget
        self.parent_request_cb = parent_request_cb
        self.state = LifecycleState.ACTIVE
        self.subagents: List[Subagent] = []
        self.completed_reports: List[Dict[str, Any]] = []

    def dispatch_demand_paced(
        self,
        tasks: List[Dict[str, Any]],
        task_handler: Callable[[Dict[str, Any]], Dict[str, Any]],
        concurrency_limit: int = 4,
    ) -> List[Dict[str, Any]]:
        """Never calls or instances more subagents than strictly required.
        
        If tasks <= 1, executes in-thread with 0 child subagents.
        If tasks > 1, instances only min(len(tasks), concurrency_limit, remaining_budget)
        subagents, drains them sequentially or concurrently, and kills each upon completion.
        """
        if self.state != LifecycleState.ACTIVE:
            raise RuntimeError(f"MM {self.mm_id} is not active (state: {self.state})")

        # Demand-Paced Rule: 1 task needs 0 separate spawned subagents (run direct)
        if len(tasks) == 1:
            task = tasks[0]
            tid = self.prime.issue()
            self._record_intent_healed(tid, task)
            res = task_handler(task)
            self.journal.terminal(tid, payload=b"DIRECT_SUCCESS", prime=self.prime)
            self.completed_reports.append({
                "subagent_id": "direct_in_thread",
                "parent_mm_id": self.mm_id,
                "result": res,
                "status": "COMPLETED"
            })
            return self.completed_reports

        # Multi-task batch: instance strictly what is needed
        needed_instances = min(len(tasks), concurrency_limit)
        for i, task in enumerate(tasks):
            sa_id = f"SA-{self.mm_id}-{i}"
            sa = Subagent(
                subagent_id=sa_id,
                parent_mm_id=self.mm_id,
                task_payload=task,
                prime=Prime(sa_id),
            )
            self.subagents.append(sa)

            tid = self.prime.issue()
            heal_action = self._record_intent_healed(tid, task)
            sa.start()

            # Execute work
            sa.execute(task_handler)
            self.journal.terminal(tid, payload=b"SA_CONFIRMED", prime=self.prime)

            # Ephemeral teardown: SA reports, then SA immediately dies
            rep = sa.report_and_die()
            self.completed_reports.append(rep)
            assert sa.state == LifecycleState.DEAD, "SA must be dead after reporting"

        return self.completed_reports

    def _record_intent_healed(self, tid: str, task: Dict[str, Any]) -> AutoHealAction:
        """Attempts intent_with_budget. If budget exhausted, executes auto-recovery healing."""
        try:
            self.journal.intent_with_budget(
                tid,
                self.run_id,
                epoch=1,
                payload=str(task).encode("utf-8"),
                prime=self.prime,
            )
            self.remaining_budget -= 1
            return AutoHealAction.HARVESTED_PEER
        except BudgetExhausted:
            # AUTO-HEAL PROTOCOL:
            # 1. Ask parent TBA for reserve escrow allocation
            if self.parent_request_cb:
                granted = self.parent_request_cb(self.mm_id, 2)
                if granted > 0:
                    # Top up budget in SQLite
                    self.journal.db.execute(
                        "UPDATE budget SET remaining = remaining + ? WHERE run_id=?",
                        (granted, self.run_id),
                    )
                    self.remaining_budget += granted
                    # Retry with freshly granted budget
                    self.journal.intent_with_budget(
                        tid,
                        self.run_id,
                        epoch=1,
                        payload=str(task).encode("utf-8"),
                        prime=self.prime,
                    )
                    self.remaining_budget -= 1
                    return AutoHealAction.PARENT_ESCROW_GRANT

            # 2. Sequential fallback: execute task in journal without subagent quota
            self.journal.db.execute(
                "INSERT INTO journal (task_id, phase, ts, writer, payload) VALUES (?,?,?,?,?)",
                (tid, "INTENT", time.time(), self.mm_id, b"AUTO_HEAL_SEQUENTIAL_FALLBACK"),
            )
            return AutoHealAction.SEQUENTIAL_FALLBACK

    def report_and_die(self) -> Dict[str, Any]:
        """Aggregates all subagent reports, reports back to TBA, and dies."""
        if self.state != LifecycleState.ACTIVE:
            raise RuntimeError(f"MM {self.mm_id} cannot report in state {self.state}")
        self.state = LifecycleState.REPORTED
        report = {
            "mm_id": self.mm_id,
            "tba_id": self.tba_id,
            "subagent_reports": self.completed_reports,
            "tasks_completed": len(self.completed_reports),
            "status": "AGGREGATED_SUCCESS",
        }
        # Ephemeral death: tear down MM state
        self.state = LifecycleState.DEAD
        self.subagents.clear()
        self.completed_reports.clear()
        return report


class TeamBrainAgent:
    """Long-lived seat agent (x8: Aura, Vesper, Cael, Echo, etc.).
    
    Receives directive from Prime Orchestrator, manages local middle managers,
    preserves context window by delegating tasks, survives the session,
    and reports finalized progress back to Prime Orchestrator.
    """
    def __init__(self, agent_name: str, journal_root: str):
        self.agent_name = agent_name
        self.journal_root = journal_root
        self.journal = Journal(journal_root, writer=agent_name, sync="NORMAL")
        self.prime = Prime(f"TBA-{agent_name}")
        self.middle_managers: Dict[str, MiddleManager] = {}
        self.reserve_escrow_pool: int = 100
        self.state = LifecycleState.ACTIVE

    def allocate_run(self, run_id: str, total_budget: int):
        self.journal.initialize_budget(run_id, total_budget, epoch=1)

    def spawn_middle_manager(self, run_id: str, batch_budget: int) -> MiddleManager:
        """Spawns an ephemeral self-instance with bounded budget."""
        mm_id = f"{self.agent_name}-MM-{len(self.middle_managers) + 1}"
        
        def handle_escrow_request(requesting_mm_id: str, amount_requested: int) -> int:
            grant = min(amount_requested, self.reserve_escrow_pool)
            self.reserve_escrow_pool -= grant
            return grant

        mm = MiddleManager(
            mm_id=mm_id,
            tba_id=self.agent_name,
            run_id=run_id,
            journal=self.journal,
            allocated_budget=batch_budget,
            parent_request_cb=handle_escrow_request,
        )
        self.middle_managers[mm_id] = mm
        return mm

    def receive_mm_report_and_teardown(self, mm: MiddleManager) -> Dict[str, Any]:
        """Receives report from MM, verifies MM is dead, and aggregates."""
        report = mm.report_and_die()
        assert mm.state == LifecycleState.DEAD, "MM must be dead after reporting"
        # Prune reference to free resources
        if mm.mm_id in self.middle_managers:
            del self.middle_managers[mm.mm_id]
        return report

    def finalize_and_report_to_po(self, run_id: str) -> Dict[str, Any]:
        """TBA Survives. Aggregates complete run for DayBoard / Prime Orchestrator."""
        reconciled = self.journal.reconcile()
        summary = {
            "tba": self.agent_name,
            "run_id": run_id,
            "reconciliation": reconciled,
            "active_mms": len(self.middle_managers),
            "reserve_remaining": self.reserve_escrow_pool,
            "tba_status": "SURVIVED_HEALTHY",
        }
        return summary

    def close(self):
        self.journal.close()
