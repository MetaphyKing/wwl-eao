"""Terminal HUD and UX status rendering module for WWL-EAO."""

import json
from pathlib import Path
from typing import Any, Dict, Optional


def render_progress_bar(current: int, total: int, width: int = 30) -> str:
    """Renders an ASCII progress bar representing completed phases."""
    if total <= 0:
        return "[?]"
    fraction = min(max(current / total, 0.0), 1.0)
    filled = int(fraction * width)
    bar = "=" * filled
    if filled < width:
        bar += ">" + " " * (width - filled - 1)
    return f"[{bar}] {int(fraction * 100)}%"


def render_hud(state: Dict[str, Any], card: Dict[str, Any], use_ansi: bool = False) -> str:
    """Renders a comprehensive terminal HUD display of the active WWL session."""
    cyan = "\033[96m" if use_ansi else ""
    green = "\033[92m" if use_ansi else ""
    yellow = "\033[93m" if use_ansi else ""
    bold = "\033[1m" if use_ansi else ""
    reset = "\033[0m" if use_ansi else ""

    spine = card.get("spine", state.get("active_spine", "BIBLE"))
    current_phase = state.get("current_phase", 0)
    total_phases = 20 if spine == "BIBLE" else 30
    idea = card.get("idea", "No idea registered")
    locks = card.get("locks", [])
    history = state.get("history", [])

    progress_bar = render_progress_bar(current_phase, total_phases, width=28)
    locks_str = ", ".join(locks) if locks else "none"

    last_event = "None"
    if history:
        last = history[-1]
        last_slug = last.get("slug", last.get("event", "UNKNOWN"))
        last_phase = last.get("phase", last.get("to_phase", "?"))
        last_event = f"P{last_phase} ({last_slug})"

    lines = [
        f"{bold}{cyan}======================================================================{reset}",
        f"{bold}{cyan}                  WORK WORK LOOP - TERMINAL HUD                       {reset}",
        f"{bold}{cyan}======================================================================{reset}",
        f" {bold}Project Idea:{reset}  {idea}",
        f" {bold}Active Spine:{reset}  {green}{spine}{reset}  |  {bold}Locks:{reset} {yellow}{locks_str}{reset}",
        f" {bold}Progress:{reset}      Phase {current_phase} of {total_phases}  {progress_bar}",
        f" {bold}Last Closed:{reset}   {last_event}",
        f"{bold}{cyan}----------------------------------------------------------------------{reset}",
    ]

    return "\n".join(lines)


def get_hud_summary(root: str | Path, use_ansi: bool = False) -> str:
    """Reads state and run card from root and produces rendered HUD text."""
    root_path = Path(root).expanduser().resolve()
    state_path = root_path / "wwl_state.json"
    card_path = root_path / "wwl_run.json"

    state = {}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except Exception:
            state = {"error": "corrupted state"}

    card = {}
    if card_path.exists():
        try:
            card = json.loads(card_path.read_text(encoding="utf-8"))
        except Exception:
            card = {"error": "corrupted run card"}

    return render_hud(state, card, use_ansi=use_ansi)
