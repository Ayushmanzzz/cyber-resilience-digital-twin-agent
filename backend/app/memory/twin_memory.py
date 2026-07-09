from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger("twin_memory")

_MEMORY_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
_MEMORY_PATH = _MEMORY_DIR / "twin_memory_data.json"


def _default_memory() -> dict:
    return {
        "simulation_count": 0,
        "attack_model_frequency": {},
        "asset_attack_frequency": {},
        "entry_point_frequency": {},
        "attack_path_frequency": {},
        "goal_frequency": {},
        "mitigation_frequency": {},
        "critical_asset_impact_frequency": {},
    }


class TwinMemory:
    def __init__(self, path: str | None = None) -> None:
        self._path = Path(path) if path else _MEMORY_PATH
        self._data: dict = _default_memory()
        self._load()

    # ── persistence ──────────────────────────────────────────────

    def _load(self) -> None:
        if self._path.exists():
            try:
                with open(self._path) as f:
                    stored = json.load(f)
                merged = _default_memory()
                merged.update(stored)
                self._data = merged
                logger.info("Twin memory loaded from %s", self._path)
            except Exception as exc:
                logger.warning("Failed to load twin memory, resetting: %s", exc)
                self._data = _default_memory()
        else:
            self._data = _default_memory()

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._path, "w") as f:
            json.dump(self._data, f, indent=2)
        logger.info("Twin memory saved to %s", self._path)

    # ── update ───────────────────────────────────────────────────

    def update_from_agent_result(self, agent_state: dict) -> None:
        ws: dict = agent_state.get("world_state", {})

        # Track attack model frequency
        attack_model = agent_state.get("attack_model") or "generic"
        self._data["attack_model_frequency"][attack_model] = (
            self._data["attack_model_frequency"].get(attack_model, 0) + 1
        )

        entry_point = (
            ws.get("entry_point")
            or (ws.get("scenario_metadata") or {}).get("entry_point")
            or ""
        )
        goal = (
            (ws.get("scenario_metadata") or {}).get("goal")
            or agent_state.get("mission", "")
        )

        if entry_point:
            self._data["entry_point_frequency"][entry_point] = (
                self._data["entry_point_frequency"].get(entry_point, 0) + 1
            )

        attack_paths: list[list[str]] = ws.get("attack_paths") or []
        for path in attack_paths:
            path_key = " -> ".join(path)
            self._data["attack_path_frequency"][path_key] = (
                self._data["attack_path_frequency"].get(path_key, 0) + 1
            )

        all_attacked: set[str] = set()
        for path in attack_paths:
            all_attacked.update(path)
        for asset_id in all_attacked:
            self._data["asset_attack_frequency"][asset_id] = (
                self._data["asset_attack_frequency"].get(asset_id, 0) + 1
            )

        if goal:
            self._data["goal_frequency"][goal] = (
                self._data["goal_frequency"].get(goal, 0) + 1
            )

        containment: dict = ws.get("containment_analysis") or {}
        strategies: list[dict] = containment.get("strategies") or []
        for strategy in strategies:
            name = strategy.get("name", "Unknown")
            self._data["mitigation_frequency"][name] = (
                self._data["mitigation_frequency"].get(name, 0) + 1
            )

        graph = ws.get("graph")
        simulation: dict = ws.get("simulation") or {}
        timelines: list[dict] = simulation.get("timelines") or []
        compromised_assets = {t["asset"] for t in timelines if "asset" in t}
        if graph is not None:
            try:
                import networkx as nx
                if isinstance(graph, nx.Graph):
                    for asset_id in compromised_assets:
                        if graph.nodes.get(asset_id, {}).get("critical", False):
                            self._data["critical_asset_impact_frequency"][asset_id] = (
                                self._data["critical_asset_impact_frequency"].get(asset_id, 0) + 1
                            )
            except Exception:
                pass

        self._data["simulation_count"] = self._data.get("simulation_count", 0) + 1
        self._save()

    def update_from_scenario_result(self, scenario_result: dict) -> None:
        updated_ws: dict = scenario_result.get("updated_world_state") or {}
        evaluation: dict = scenario_result.get("evaluation") or {}
        simulation: dict = scenario_result.get("simulation") or {}
        containment: dict = scenario_result.get("containment_analysis") or {}
        scenario: dict = scenario_result.get("scenario") or {}

        # Track attack model frequency (from simulation metadata or fallback)
        attack_model = simulation.get("attack_model") or "generic"
        self._data["attack_model_frequency"][attack_model] = (
            self._data["attack_model_frequency"].get(attack_model, 0) + 1
        )

        entry_point = scenario.get("entry_point") or updated_ws.get("entry_point") or ""
        goal = scenario.get("goal") or scenario.get("name") or ""

        if entry_point:
            self._data["entry_point_frequency"][entry_point] = (
                self._data["entry_point_frequency"].get(entry_point, 0) + 1
            )

        attack_paths: list[list[str]] = updated_ws.get("attack_paths") or []
        for path in attack_paths:
            path_key = " -> ".join(path)
            self._data["attack_path_frequency"][path_key] = (
                self._data["attack_path_frequency"].get(path_key, 0) + 1
            )

        all_attacked: set[str] = set()
        for path in attack_paths:
            all_attacked.update(path)
        for asset_id in all_attacked:
            self._data["asset_attack_frequency"][asset_id] = (
                self._data["asset_attack_frequency"].get(asset_id, 0) + 1
            )

        if goal:
            self._data["goal_frequency"][goal] = (
                self._data["goal_frequency"].get(goal, 0) + 1
            )

        strategies: list[dict] = containment.get("strategies") or []
        for strategy in strategies:
            name = strategy.get("name", "Unknown")
            self._data["mitigation_frequency"][name] = (
                self._data["mitigation_frequency"].get(name, 0) + 1
            )

        best_strategy = evaluation.get("best_strategy")
        if best_strategy and isinstance(best_strategy, dict):
            name = best_strategy.get("name", "Unknown")
            self._data["mitigation_frequency"][name] = (
                self._data["mitigation_frequency"].get(name, 0) + 1
            )

        self._data["simulation_count"] = self._data.get("simulation_count", 0) + 1
        self._save()

    def get_raw_frequencies(self) -> dict[str, Any]:
        return {
            "simulation_count": self._data["simulation_count"],
            "attack_model_frequency": dict(self._data["attack_model_frequency"]),
            "asset_attack_frequency": dict(self._data["asset_attack_frequency"]),
            "entry_point_frequency": dict(self._data["entry_point_frequency"]),
            "attack_path_frequency": dict(self._data["attack_path_frequency"]),
            "goal_frequency": dict(self._data["goal_frequency"]),
            "mitigation_frequency": dict(self._data["mitigation_frequency"]),
            "critical_asset_impact_frequency": dict(self._data["critical_asset_impact_frequency"]),
        }

    # ── query ────────────────────────────────────────────────────

    def get_summary(self) -> dict[str, Any]:
        data = self._data

        top_attacked = sorted(
            data["asset_attack_frequency"].items(),
            key=lambda x: -x[1],
        )[:5]

        top_entry_points = sorted(
            data["entry_point_frequency"].items(),
            key=lambda x: -x[1],
        )[:5]

        common_paths = sorted(
            data["attack_path_frequency"].items(),
            key=lambda x: -x[1],
        )[:5]

        top_critical = sorted(
            data["critical_asset_impact_frequency"].items(),
            key=lambda x: -x[1],
        )[:5]

        top_mitigations = sorted(
            data["mitigation_frequency"].items(),
            key=lambda x: -x[1],
        )[:5]

        return {
            "simulation_count": data["simulation_count"],
            "top_attacked_assets": [
                {"asset": k, "count": v} for k, v in top_attacked
            ],
            "top_entry_points": [
                {"entry_point": k, "count": v} for k, v in top_entry_points
            ],
            "most_common_attack_paths": [
                {"path": k, "count": v} for k, v in common_paths
            ],
            "most_impacted_critical_assets": [
                {"asset": k, "count": v} for k, v in top_critical
            ],
            "most_recommended_mitigations": [
                {"mitigation": k, "count": v} for k, v in top_mitigations
            ],
        }


twin_memory = TwinMemory()
