"""Containment Strategy Engine tool.

Evaluates four predefined containment strategies against the simulation
results and writes a deterministic analysis into
``world_state["containment_analysis"]``.
"""

from __future__ import annotations

from ..agent.state import AgentState
from .base import Tool, tool_result


def _build_network_segmentation(
    impacted: int, depth: int, path_count: int
) -> dict | None:
    """Segment the network to limit breach propagation.

    Only recommended when the attack reaches more than 3 hops.
    Reduces effective attack depth by 2.
    """
    if depth <= 3:
        return None

    saved = min(impacted, path_count * 2)
    return {
        "name": "Network Segmentation",
        "estimated_assets_saved": saved,
        "new_attack_depth": max(depth - 2, 1),
        "estimated_downtime": "Medium",
    }


def _build_disable_endpoint(
    critical: int, depth: int
) -> dict | None:
    """Isolate the compromised critical asset.

    Only relevant when at least one critical asset was hit.
    """
    if critical <= 0:
        return None

    return {
        "name": "Disable Compromised Endpoint",
        "estimated_assets_saved": 1,
        "new_attack_depth": depth,
        "estimated_downtime": "Low",
    }


def _build_enable_mfa(impacted: int, depth: int) -> dict:
    """Add a second authentication factor to reduce the blast radius.

    Always applicable.  Estimated 20 % reduction in impacted assets.
    """
    saved = max(int(impacted * 0.2), 1) if impacted > 0 else 0
    return {
        "name": "Enable MFA",
        "estimated_assets_saved": saved,
        "new_attack_depth": depth,
        "estimated_downtime": "Low",
    }


def _build_block_lateral_movement(
    impacted: int, depth: int, path_count: int
) -> dict:
    """Harden east-west traffic rules to prevent hop-to-hop spread.

    Shaves one hop off every attack path.
    """
    saved = min(impacted, path_count * 1) if path_count > 0 else 0
    return {
        "name": "Block Lateral Movement",
        "estimated_assets_saved": saved,
        "new_attack_depth": max(depth - 1, 1),
        "estimated_downtime": "Low",
    }


class ContainmentStrategyEngine(Tool):
    """Deterministic containment-strategy evaluator.

    Reads simulation metrics from ``world_state["simulation"]`` and
    produces a list of recommended strategies with estimated impact.
    """

    @property
    def name(self) -> str:
        return "analyze_containment"

    def execute(self, state: AgentState) -> dict:
        try:
            sim = state.get("world_state", {}).get("simulation", {})
            impacted = sim.get("total_assets_impacted", 0)
            depth = sim.get("maximum_attack_depth", 0)
            critical = sim.get("critical_assets_impacted", 0)
            timelines = sim.get("timelines", [])
            path_count = len(timelines)

            strategies: list[dict] = []

            seg = _build_network_segmentation(impacted, depth, path_count)
            if seg is not None:
                strategies.append(seg)

            endpoint = _build_disable_endpoint(critical, depth)
            if endpoint is not None:
                strategies.append(endpoint)

            strategies.append(_build_enable_mfa(impacted, depth))
            strategies.append(_build_block_lateral_movement(impacted, depth, path_count))

            state["world_state"]["containment_analysis"] = {
                "strategies": strategies,
            }

            return tool_result("success", self.name, "Containment strategies evaluated.")
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
