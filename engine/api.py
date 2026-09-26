"""High-level programmatic API for the unified WWL-EAO kernel."""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from engine.p13b_prime import Journal, Prime
from engine.eao_hierarchy import TeamBrainAgent, MiddleManager, Subagent
from engine.lockglass import LockglassKernel, ARMED_EDGES
from wwl_phase.bind import bind
from wwl_phase.gate import run_gate
from wwl_phase.rollback import rollback
from wwl_phase.token import close_phase



class WWLSession:
    """Programmatic session wrapper for managing WWL-EAO phase transitions and journals."""

    def __init__(
        self,
        root: str | Path,
        idea: str = "",
        spine: str = "BIBLE",
        locks: Optional[List[str]] = None,
        writer: str = "api_session",
    ):
        self.root = Path(root).expanduser().resolve()
        self.idea = idea
        self.spine = spine
        self.locks = locks or []
        self.writer = writer
        self._journal: Optional[Journal] = None
        self._prime: Optional[Prime] = None

    @property
    def journal(self) -> Journal:
        """Lazily instantiates and returns the SQLite WAL journal."""
        if self._journal is None:
            self._journal = Journal(str(self.root), writer=self.writer, sync="NORMAL")
        return self._journal

    @property
    def prime(self) -> Prime:
        """Lazily instantiates and returns the task ID authority."""
        if self._prime is None:
            self._prime = Prime(f"prime-{self.writer}")
        return self._prime

    def __enter__(self) -> "WWLSession":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close_session()

    def close_session(self) -> None:
        """Closes active journal database connections safely."""
        if self._journal is not None:
            try:
                self._journal.close()
            except Exception:
                pass
            self._journal = None

    def start(self, idea: Optional[str] = None, spine: Optional[str] = None) -> Dict[str, Any]:
        """Initializes a new WWL run card in start mode."""
        active_idea = idea or self.idea
        active_spine = spine or self.spine
        return bind(
            self.root,
            action="start",
            idea=active_idea,
            spine=active_spine,
            locks=self.locks,
        )

    def advance(self) -> Dict[str, Any]:
        """Advances to or binds the next eligible phase."""
        return bind(self.root, action="continue")

    def gate_artifact(
        self,
        draft_path: str | Path,
        phase: int,
        slug: str,
        publish_path: str | Path,
        scores: Optional[Dict[str, float]] = None,
        dry_run: bool = False,
        code_file: Optional[str | Path] = None,
    ) -> Dict[str, Any]:
        """Evaluates candidate draft against programmatic, AST, and qualitative gates."""
        return run_gate(
            self.root,
            str(draft_path),
            phase=phase,
            slug=slug,
            scores=scores,
            publish=str(publish_path),
            dry_run=dry_run,
            code=str(code_file) if code_file else None,
        )

    def close_current_phase(
        self,
        phase: int,
        spine: Optional[str] = None,
        locks: Optional[str] = None,
        tokens_in: str = "UNKNOWN",
        tokens_out: str = "UNKNOWN",
    ) -> Dict[str, Any]:
        """Issues completion token and advances the phase pointer."""
        active_spine = spine or self.spine
        active_locks = locks if locks is not None else "none"
        return close_phase(
            phase=phase,
            spine=active_spine,
            locks=active_locks,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
        )

    def revert(self, target_phase: int, reason: str = "") -> Dict[str, Any]:
        """Rolls back the current phase to target_phase with atomic history logging."""
        return rollback(self.root, target_phase=target_phase, reason=reason)

    def get_state(self) -> Dict[str, Any]:
        """Reads and returns current wwl_state.json content."""
        state_path = self.root / "wwl_state.json"
        if not state_path.exists():
            return {}
        return json.loads(state_path.read_text(encoding="utf-8"))

    def initialize_budget(self, run_id: str, amount: int, epoch: int = 1) -> None:
        """Configures budget allocation for a given run and epoch."""
        self.journal.initialize_budget(run_id, amount, epoch)

    def record_intent(self, run_id: str, epoch: int = 1, payload: bytes = b"") -> str:
        """Issues task ID and records atomic intent with budget decrement."""
        task_id = self.prime.issue()
        self.journal.intent_with_budget(task_id, run_id, epoch, payload=payload, prime=self.prime)
        return task_id

    def record_terminal(self, task_id: str, payload: bytes = b"") -> None:
        """Records terminal phase resolution in journal."""
        self.journal.terminal(task_id, payload=payload, prime=self.prime)

    def create_team_brain_agent(self, agent_name: str) -> TeamBrainAgent:
        """Instantiates a TeamBrainAgent bound to the session workspace root."""
        return TeamBrainAgent(agent_name=agent_name, journal_root=str(self.root))

    def get_lockglass_kernel(self) -> LockglassKernel:
        """Returns the Predictive Asynchronous Phase Lookahead (PAPR) kernel."""
        return LockglassKernel(root=self.root)

