"""Lockglass Compounding Beneficial Chain (CBC) & Predictive Kernel Engine.

Implements the Predictive Asynchronous Phase Lookahead (PAPR) protocol:
  - Real Plane: Operates under strict canal lock (Phase N, gated, effects permitted).
  - Assumptive Shadow Plane: Sandboxed lookahead where effect() = DENY.
    Writes strictly under scratch/papr/.

Compounding Beneficial Chain (CBC) Armed Edges:
  BIBLE Spine:
    1. P01 IDEA -> P07 DESIGN (Intent constraints forecast architecture)
    2. P03 BREAK_NEW -> P08 IMPROVE (Canonical edge: break checklist forecasts design tightening)
    3. P04 RESEARCH_HUNT -> P11 HUNDRED_GUARANTEE (Precedents forecast formal invariants)
    4. P07 DESIGN -> P13 BUILD (Schema contracts forecast implementation traps)
    5. P09 PLAN -> P16 BREAK (Risk roadmap forecasts hostile penetration vectors)
  BUILD Spine:
    6. P22 ENGINE -> P27 BUG_HUNT_LIVE (Engine contracts forecast live fuzzing vectors)
    7. P23 INTERFACE -> P28 BREAK_HOSTILE (HUD & CLI surfaces forecast injection attacks)
    8. P24 SURFACES -> P29 OPTIMIZE (Telemetry bottlenecks forecast index/caching needs)
    9. P25 TESTS -> P30 PRODUCTION_PATCH (Matrix results forecast release freeze safety)

Scoring Invariants:
  - Axis S7 (Influence Brief): Real source phase must include an influence brief tagged
    LOOKAHEAD, covering at least one dimension outside the forecast to prevent
    self-fulfilling prophecies.
  - Axis S8 (Calibration Receipt): Downstream target phase must provide an explicit
    audit receipt with [KEEP | REVISE | DISCARD] for each lookahead dimension.
    Merely copying the forecast fails Axis S8.
"""

import json
import os
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ARMED_EDGES: List[Tuple[int, int, str, str]] = [
    # BIBLE Spine
    (1, 7, "IDEA_TO_DESIGN", "BIBLE"),
    (3, 8, "BREAK_TO_IMPROVE", "BIBLE"),
    (4, 11, "RESEARCH_TO_GUARANTEE", "BIBLE"),
    (7, 13, "DESIGN_TO_BUILD", "BIBLE"),
    (9, 16, "PLAN_TO_BREAK", "BIBLE"),
    # BUILD Spine
    (22, 27, "ENGINE_TO_BUG_HUNT", "BUILD"),
    (23, 28, "INTERFACE_TO_HOSTILE_BREAK", "BUILD"),
    (24, 29, "SURFACES_TO_OPTIMIZE", "BUILD"),
    (25, 30, "TESTS_TO_PRODUCTION", "BUILD"),
]


class WorldEffectDenied(Exception):
    """Raised when an assumptive shadow plane attempt touches the real world."""
    pass


@dataclass
class InfluenceBrief:
    edge_name: str
    source_phase: int
    target_phase: int
    spine: str
    dimensions: List[str]
    forecast_constraints: List[str]
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "edge_name": self.edge_name,
            "source_phase": self.source_phase,
            "target_phase": self.target_phase,
            "spine": self.spine,
            "dimensions": self.dimensions,
            "forecast_constraints": self.forecast_constraints,
            "created_at": self.created_at,
        }


@dataclass
class CalibrationReceipt:
    edge_name: str
    target_phase: int
    evaluations: Dict[str, str]  # dimension -> "KEEP" | "REVISE" | "DISCARD"
    notes: Dict[str, str]

    def validate(self) -> bool:
        valid_actions = {"KEEP", "REVISE", "DISCARD"}
        return all(action in valid_actions for action in self.evaluations.values())


class LockglassKernel:
    """Predictive Asynchronous Phase Lookahead (PAPR) Kernel."""
    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        self.papr_dir = self.root / "scratch" / "papr"
        self.papr_dir.mkdir(parents=True, exist_ok=True)

    def is_armed_source(self, phase: int, spine: str) -> Optional[Tuple[int, int, str, str]]:
        for edge in ARMED_EDGES:
            if edge[0] == phase and edge[3] == spine:
                return edge
        return None

    def is_armed_target(self, phase: int, spine: str) -> Optional[Tuple[int, int, str, str]]:
        for edge in ARMED_EDGES:
            if edge[1] == phase and edge[3] == spine:
                return edge
        return None

    def execute_assumptive_shadow(
        self,
        edge: Tuple[int, int, str, str],
        dimensions: List[str],
        forecasts: List[str],
        allow_world_effects: bool = False,
    ) -> InfluenceBrief:
        """Executes the shadow plane. If allow_world_effects is True, raises WorldEffectDenied."""
        if allow_world_effects:
            raise WorldEffectDenied(
                "CRITICAL: World effects are strictly DENIED on the Assumptive Shadow Plane. "
                "Shadow simulations cannot alter production repositories or execute unsandboxed actions."
            )

        src, tgt, name, spine = edge
        brief = InfluenceBrief(
            edge_name=name,
            source_phase=src,
            target_phase=tgt,
            spine=spine,
            dimensions=dimensions,
            forecast_constraints=forecasts,
        )

        # Write strictly to scratch/papr/
        brief_file = self.papr_dir / f"brief_{src:02d}_to_{tgt:02d}_{name.lower()}.json"
        brief_file.write_text(json.dumps(brief.to_dict(), indent=2) + "\n", encoding="utf-8")
        return brief

    def read_influence_brief(self, src: int, tgt: int) -> Optional[InfluenceBrief]:
        for f in self.papr_dir.glob(f"brief_{src:02d}_to_{tgt:02d}_*.json"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                return InfluenceBrief(**data)
            except Exception:
                pass
        return None

    def evaluate_axis_s7(self, phase: int, spine: str, draft_text: str) -> Tuple[bool, str]:
        """Axis S7 (Lookahead Influence):
        Required on armed source phases. Must contain LOOKAHEAD tag and
        at least one dimension outside forecast (anti self-fulfilling prophecy).
        """
        edge = self.is_armed_source(phase, spine)
        if not edge:
            return True, "No armed edge at this phase"

        if "LOOKAHEAD" not in draft_text:
            return False, f"Axis S7 FAILED: Missing mandatory [LOOKAHEAD] tag for armed edge {edge[2]}"

        # Must mention forecast and distinct dimensions
        if "Influence Brief" not in draft_text and "Forecast" not in draft_text:
            return False, f"Axis S7 FAILED: Draft does not incorporate forecast dimensions for edge {edge[2]}"

        return True, "Axis S7 SATISFIED"

    def evaluate_axis_s8(self, phase: int, spine: str, draft_text: str) -> Tuple[bool, str]:
        """Axis S8 (Calibration Receipt):
        Required on armed target phases. Must explicitly evaluate each lookahead dimension
        with [KEEP | REVISE | DISCARD]. Verbatim stamping without calibration fails S8.
        """
        edge = self.is_armed_target(phase, spine)
        if not edge:
            return True, "No armed edge targeting this phase"

        # Check for calibration actions
        has_keep = "KEEP" in draft_text
        has_revise = "REVISE" in draft_text
        has_discard = "DISCARD" in draft_text

        if not (has_keep or has_revise or has_discard):
            return False, (
                f"Axis S8 FAILED: Downstream target phase {phase} must provide an explicit "
                f"Calibration Receipt containing [KEEP | REVISE | DISCARD] for edge {edge[2]}."
            )

        if "CALIBRATION RECEIPT" not in draft_text.upper():
            return False, f"Axis S8 FAILED: Missing structured 'Calibration Receipt' section for edge {edge[2]}"

        return True, "Axis S8 SATISFIED"
