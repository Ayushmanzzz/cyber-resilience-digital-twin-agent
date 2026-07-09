"""Evaluation Engine tool.

Reads simulation and containment-analysis results, then produces a
deterministic overall-risk rating and selects the best containment
strategy.  All output is written to ``world_state["evaluation"]``.
"""

from enum import IntEnum

from ..agent.state import AgentState
from .attack_models import get_behaviour
from .base import Tool, tool_result


class _DowntimeRank(IntEnum):
    LOW = 0
    MEDIUM = 1
    HIGH = 2


def _rate_risk(depth: int, severity_weight: float = 1.0) -> str:
    adjusted = int(depth * severity_weight)
    if adjusted >= 5:
        return "HIGH"
    if adjusted >= 3:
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


def _fallback_strategy(attack_model: str) -> dict:
    """Return a minimal strategy when containment analysis produced nothing."""
    behaviour = get_behaviour(attack_model)
    return {
        "name": behaviour.preferred_mitigation,
        "estimated_assets_saved": 0,
        "new_attack_depth": 0,
        "estimated_downtime": "Medium",
    }


class EvaluationEngine(Tool):
    """Evaluates overall cyber resilience and selects the best containment strategy.

    The engine always produces a result — it never skips evaluation even when
    simulation or containment data is empty.  Confidence reflects data quality.
    """

    @property
    def name(self) -> str:
        return "evaluate_resilience"

    def execute(self, state: AgentState) -> dict:
        try:
            attack_model = state.get("attack_model", "generic")
            behaviour = get_behaviour(attack_model)

            sim = state.get("world_state", {}).get("simulation", {})
            containment = state.get("world_state", {}).get("containment_analysis", {})

            depth = sim.get("maximum_attack_depth", 0)
            overall_risk = _rate_risk(depth, behaviour.severity_weight)

            strategies = containment.get("strategies", [])
            best_strategy = _pick_best_strategy(strategies)

            # When containment produced no strategies, use the attack model's
            # preferred mitigation as a fallback so evaluation is never empty.
            if best_strategy is None:
                best_strategy = _fallback_strategy(attack_model)

            timelines = sim.get("timelines", [])

            has_timelines = bool(timelines)
            has_strategies = bool(strategies)

            if has_timelines and has_strategies:
                confidence = 0.85
            elif has_timelines or has_strategies:
                confidence = 0.35
            else:
                confidence = 0.0

            state["world_state"]["evaluation"] = {
                "overall_risk": overall_risk,
                "confidence": confidence,
                "best_strategy": best_strategy,
                "attack_model": attack_model,
                "attack_model_display": behaviour.display_name,
            }

            return tool_result("success", self.name, "Cyber resilience evaluated.")
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
