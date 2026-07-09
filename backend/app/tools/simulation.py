"""Simulation Engine tool.

Walks each attack path and produces a deterministic timeline of compromised
assets.  All results are written into ``world_state["simulation"]``.

When ``state["experiments"]`` is present the tool also produces per-experiment
results stored under ``world_state["simulation"]["experiment_results"]``.
"""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx

from ..agent.state import AgentState
from .attack_models import get_behaviour
from .base import Tool, tool_result

logger = logging.getLogger("simulation")


def _build_timeline(path: list[str]) -> list[dict[str, Any]]:
    """Return a list of {time, asset, status} dicts for one attack path."""
    return [
        {"time": idx, "asset": asset_id, "status": "Compromised"}
        for idx, asset_id in enumerate(path)
    ]


def _count_critical_assets(
    graph: nx.Graph, paths: list[list[str]]
) -> int:
    """Return the number of distinct *critical* assets touched by any path."""
    touched: set[str] = set()
    for path in paths:
        for asset_id in path:
            if graph.nodes.get(asset_id, {}).get("critical", False):
                touched.add(asset_id)
    return len(touched)


def _filter_paths_by_assets(
    paths: list[list[str]], assets: list[str]
) -> list[list[str]]:
    """Keep only paths that contain at least one of the *assets*."""
    if not assets:
        return list(paths)
    asset_set = set(assets)
    return [p for p in paths if asset_set.intersection(p)]


def _build_experiment_results(
    state: AgentState,
    paths: list[list[str]],
) -> list[dict[str, Any]]:
    """Build per-experiment simulation results from ``state["experiments"]``.

    Returns an empty list when no experiments are present.
    """
    experiments = state.get("experiments", [])
    if not experiments:
        return []

    results: list[dict[str, Any]] = []
    for exp in experiments:
        filtered = _filter_paths_by_assets(paths, list(exp.required_assets))
        affected = sorted(
            {a for p in filtered for a in p}
        ) if filtered else list(exp.required_assets)

        results.append({
            "experiment_id": exp.id,
            "objective": exp.objective,
            "affected_assets": affected,
            "simulated_attack_path": filtered,
            "impact_summary": (
                f"Simulated {len(filtered)} path(s) affecting {len(affected)} asset(s)."
            ),
            "success": len(filtered) > 0,
        })

    logger.info("Executed %d experiment(s).", len(results))
    return results


class SimulationEngine(Tool):
    """Deterministic attack-path simulator.

    For every path in ``attack_paths`` this tool produces a timeline showing
    the sequential compromise of each asset along the route.

    When experiment objects are present in ``state["experiments"]`` additional
    per-experiment results are stored under
    ``world_state["simulation"]["experiment_results"]``.
    """

    @property
    def name(self) -> str:
        return "simulate_attack"

    def execute(self, state: AgentState) -> dict:
        try:
            attack_model = state.get("attack_model", "generic")
            behaviour = get_behaviour(attack_model)
            logger.debug("Simulating attack model: %s (%s)", attack_model, behaviour.display_name)

            paths: list[list[str]] = state.get("world_state", {}).get("attack_paths", [])
            graph: nx.Graph | None = state.get("world_state", {}).get("graph")

            if not paths:
                state["world_state"]["simulation"] = {
                    "timelines": [],
                    "total_assets_impacted": 0,
                    "maximum_attack_depth": 0,
                    "critical_assets_impacted": 0,
                    "attack_model": attack_model,
                    "attack_model_display": behaviour.display_name,
                    "preferred_mitigation": behaviour.preferred_mitigation,
                    "experiment_results": _build_experiment_results(state, paths),
                }
                return tool_result("success", self.name, "No attack paths to simulate")

            timelines = [_build_timeline(p) for p in paths]
            all_impacted: set[str] = {a for p in paths for a in p}
            max_depth = max(len(p) for p in paths)
            critical_count = (
                _count_critical_assets(graph, paths) if graph is not None else 0
            )

            # Apply propagation factor to estimate effective impact
            effective_impact = max(1, int(len(all_impacted) * behaviour.propagation_factor))

            state["world_state"]["simulation"] = {
                "timelines": timelines,
                "total_assets_impacted": effective_impact,
                "maximum_attack_depth": max_depth,
                "critical_assets_impacted": critical_count,
                "attack_model": attack_model,
                "attack_model_display": behaviour.display_name,
                "preferred_mitigation": behaviour.preferred_mitigation,
                "severity_weight": behaviour.severity_weight,
                "experiment_results": _build_experiment_results(state, paths),
            }

            return tool_result("success", self.name, f"{behaviour.display_name} simulation completed.")
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
