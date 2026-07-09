"""Attack Planner tool.

Enumerates all simple paths between an entry point and a target asset
in the digital-twin graph stored in ``world_state["graph"]``, then
writes the result back to ``world_state["attack_paths"]``.
"""

import networkx as nx

from ..agent.state import AgentState
from .base import Tool, tool_result


class AttackPlanner(Tool):
    """Finds all possible attack paths in the organisation's network graph."""

    @property
    def name(self) -> str:
        return "plan_attack"

    def execute(self, state: AgentState) -> dict:
        try:
            graph: nx.Graph | None = state.get("world_state", {}).get("graph")
            if graph is None:
                state["world_state"]["attack_paths"] = []
                return tool_result("success", self.name, "No graph available")

            entry_point = state.get("world_state", {}).get("entry_point")
            target = state.get("world_state", {}).get("target")

            if not entry_point or not target:
                state["world_state"]["attack_paths"] = []
                return tool_result(
                    "success", self.name, "Missing entry_point or target"
                )

            if entry_point not in graph or target not in graph:
                state["world_state"]["attack_paths"] = []
                return tool_result(
                    "success", self.name, "Entry point or target not in graph"
                )

            try:
                paths = list(nx.all_simple_paths(graph, entry_point, target))
            except nx.NetworkXNoPath:
                paths = []

            state["world_state"]["attack_paths"] = paths

            return tool_result(
                "success",
                self.name,
                f"Found {len(paths)} attack path(s) from {entry_point} to {target}",
            )
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
