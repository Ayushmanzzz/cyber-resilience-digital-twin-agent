"""Twin Builder tool.

Builds a NetworkX graph from the asset-and-connection description stored in
``world_state`` and places it back into ``world_state["graph"]`` for
downstream tools to consume.
"""

import networkx as nx

from ..agent.state import AgentState
from .base import Tool, tool_result


class TwinBuilder(Tool):
    """Constructs a NetworkX graph representing the organisation's digital twin."""

    @property
    def name(self) -> str:
        return "build_twin"

    def execute(self, state: AgentState) -> dict:
        try:
            raw_assets = state.get("world_state", {}).get("assets")
            assets = raw_assets if isinstance(raw_assets, list) else []
            graph = nx.Graph()

            for asset in assets:
                asset_id = asset.get("id")
                if asset_id is None:
                    continue

                node_attrs = {k: v for k, v in asset.items() if k != "connected_to"}
                graph.add_node(asset_id, **node_attrs)

                for neighbour in (asset.get("connected_to") or []):
                    graph.add_edge(asset_id, neighbour)

            state["world_state"]["graph"] = graph

            return tool_result(
                "success",
                self.name,
                f"Built digital-twin graph with "
                f"{graph.number_of_nodes()} nodes and "
                f"{graph.number_of_edges()} edges",
            )
        except Exception as exc:
            return tool_result("error", self.name, "Tool execution failed.", [str(exc)])
