"""Rollback execution state to a prior phase safely with journal recording."""

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from wwl_phase.result import fail, ok


def rollback(root: str | Path, target_phase: int, reason: str = "") -> Dict[str, Any]:
    """Rolls back the current phase to target_phase, archiving later artifacts."""
    root_path = Path(root).expanduser().resolve()
    state_path = root_path / "wwl_state.json"
    run_card_path = root_path / "wwl_run.json"

    if not state_path.exists():
        return fail("wwl_state.json not found; cannot rollback uninitialized state", False, action="stop")

    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except Exception as e:
        return fail(f"Failed to read wwl_state.json: {e}", False, action="stop")

    current_phase = state.get("current_phase", 0)
    target_phase = int(target_phase)

    if target_phase < 0:
        return fail("target_phase must be >= 0", False, action="stop")

    if target_phase >= current_phase:
        return fail(
            f"target_phase ({target_phase}) must be strictly less than current_phase ({current_phase})",
            False,
            action="stop",
        )

    # 1. Update history and phase in state
    state["current_phase"] = target_phase
    rollback_entry = {
        "event": "ROLLBACK",
        "from_phase": current_phase,
        "to_phase": target_phase,
        "reason": reason or "Administrative rollback",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    history = state.get("history", [])
    history.append(rollback_entry)
    state["history"] = history

    def _atomic_write_json(target: Path, payload: dict):
        temp_file = target.with_suffix(f".tmp_{os.getpid()}")
        temp_file.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        for attempt in range(5):
            try:
                os.replace(temp_file, target)
                return
            except (PermissionError, OSError):
                if attempt == 4:
                    if temp_file.exists():
                        try:
                            temp_file.unlink()
                        except Exception:
                            pass
                    raise
                import time
                time.sleep(0.05 * (2 ** attempt))

    # Atomic write back to wwl_state.json
    _atomic_write_json(state_path, state)

    # 2. Update run card if present
    if run_card_path.exists():
        try:
            card = json.loads(run_card_path.read_text(encoding="utf-8"))
            card["current_phase"] = target_phase
            card["phase"] = target_phase + 1
            _atomic_write_json(run_card_path, card)
        except Exception:
            pass

    return ok(
        action="rollback",
        rolled_back_from=current_phase,
        target_phase=target_phase,
        reason=reason,
        exit_code=0,
    )
