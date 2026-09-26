"""Multi-surface presentation and report exporter module for WWL-EAO."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


def export_json_telemetry(root: str | Path) -> Dict[str, Any]:
    """Generates structured JSON telemetry aggregating state, card, and filesystem data."""
    root_path = Path(root).expanduser().resolve()
    state_file = root_path / "wwl_state.json"
    card_file = root_path / "wwl_run.json"

    state = {}
    if state_file.exists():
        try:
            state = json.loads(state_file.read_text(encoding="utf-8"))
        except Exception:
            state = {"error": "unreadable state"}

    card = {}
    if card_file.exists():
        try:
            card = json.loads(card_file.read_text(encoding="utf-8"))
        except Exception:
            card = {"error": "unreadable run card"}

    current_phase = state.get("current_phase", 0)
    spine = card.get("spine", state.get("active_spine", "BIBLE"))
    total_phases = 20 if spine == "BIBLE" else 30
    completion_pct = round((current_phase / total_phases) * 100, 1) if total_phases else 0.0

    history = state.get("history", [])

    return {
        "telemetry_version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "workspace_root": str(root_path),
        "idea": card.get("idea", ""),
        "spine": spine,
        "current_phase": current_phase,
        "total_phases": total_phases,
        "completion_percentage": completion_pct,
        "locks": card.get("locks", []),
        "history_count": len(history),
        "last_history_entry": history[-1] if history else None,
    }


def export_markdown_report(root: str | Path) -> str:
    """Generates an audit-ready Markdown report detailing full phase history and lock registers."""
    telemetry = export_json_telemetry(root)
    root_path = Path(root).expanduser().resolve()
    state_file = root_path / "wwl_state.json"

    history = []
    if state_file.exists():
        try:
            state = json.loads(state_file.read_text(encoding="utf-8"))
            history = state.get("history", [])
        except Exception:
            pass

    lines = [
        f"# WWL-EAO Execution Audit Report",
        f"",
        f"- **Generated:** {telemetry['timestamp']}",
        f"- **Project Idea:** {telemetry['idea']}",
        f"- **Active Spine:** {telemetry['spine']}",
        f"- **Progress:** Phase {telemetry['current_phase']} of {telemetry['total_phases']} ({telemetry['completion_percentage']}%)",
        f"- **Active Locks:** {', '.join(telemetry['locks']) if telemetry['locks'] else 'None'}",
        f"",
        f"## Phase History Ledger",
        f"",
        f"| Phase | Slug / Event | Timestamp | Status |",
        f"| :--- | :--- | :--- | :--- |",
    ]

    for item in history:
        p = item.get("phase", item.get("to_phase", "-"))
        slug = item.get("slug", item.get("event", "UNKNOWN"))
        ts = item.get("timestamp", "-")
        status = item.get("status", item.get("reason", "COMPLETE"))
        lines.append(f"| P{p} | `{slug}` | {ts} | {status} |")

    if not history:
        lines.append("| - | *No history recorded* | - | - |")

    lines.append("")
    return "\n".join(lines)
