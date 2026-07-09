"""Evaluation Engine tool.

Reads simulation and containment-analysis results, then produces a
deterministic overall-risk rating and selects the best containment
strategy.  All output is written to ``world_state["evaluation"]``.
"""

from enum import IntEnum

from ..agent.state import AgentState
from .base import Tool, tool_result


class _DowntimeRank(IntEnum):
    LOW = 0
    MEDIUM = 1
    HIGH = 2


def _rate_risk(depth: int) -> str:
    if depth >= 5:
        return "HIGH"
    if depth >= 3:
        return "MEDIUM"
    return "LOW"


def _pick_best_strategy(strategies: list[dict]) -> dict | None:
    """Return the best strategy by (lowest depth, most assets saved, lowest downtime)."""
    if not strategies:
        return None

    def sort_key(s: dict) -> tuple:
        return (
            s.get("new_attack_depth", 999),
            -s.get("estimated_assets_saved", 0),
            _DowntimeRank[s.get("estimated_downtime", "HIGH").upper()],
        )

    return min(strategies, key=sort_key)


class EvaluationEngine(Tool):
    """Evaluates overall cyber resilience and selects the best containment strategy."""

    @property
    def name(self) -> str:
        return "evaluate_resilience"

    def execute(self, state: AgentState) -> dict:
        try:
            sim = state.get("world_state", {}).get("simulation", {})
            containment = state.get("world_state", {}).get("containment_analysis", {})

            depth = sim.get("maximum_attack_depth", 0)
            overall_risk = _rate_risk(depth)

            strategies = containment.get("strategies", [])
            best_strategy = _pick_best_strategy(strategies)

            has_data = bool(sim.get("timelines")) and bool(strategies)
            confidence = 0.91 if has_data else 0.35

            state["world_state"]["evaluation"] = {
                "overall_risk": overall_risk,
                "confidence": confidence,
                "best_strategy": best_strategy,
            }

            return tool_result("success", self.name, "Cyber resilience evaluated.")
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
