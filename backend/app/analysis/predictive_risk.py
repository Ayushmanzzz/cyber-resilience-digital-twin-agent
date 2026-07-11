"""Predictive Risk Engine for the Cyber Resilience Digital Twin Agent.

Deterministically predicts future cyber risk based on world state, simulation
data, twin memory history, and root cause analysis.  No LLM calls, no randomness.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("predictive_risk")

# ── Weight constants for asset risk scoring ──────────────────────────
CRITICAL_WEIGHT = 3.0
ENTRY_POINT_WEIGHT = 2.0
MEMORY_FREQ_SCALE = 1.0
ATTACK_PATH_FREQ_SCALE = 0.5
DEGREE_SCALE = 0.3

# ── Network risk thresholds ─────────────────────────────────────────
RISK_HIGH_THRESHOLD = 6.0
RISK_MEDIUM_THRESHOLD = 3.0


@dataclass
class PredictiveRiskAnalysis:
    """Structured prediction of future cyber risk.

    Every field is derived deterministically from available data —
    never hallucinated.
    """

    highest_risk_asset: str = ""
    predicted_next_target: str = ""
    predicted_attack_path: str = ""
    predicted_attack_depth: int = 0
    predicted_network_risk: str = "LOW"
    confidence: float = 0.0
    reasoning: str = ""
    top_risk_assets: list[dict[str, Any]] = field(default_factory=list)


class PredictiveRiskEngine:
    """Predicts future cyber risk from world state, simulation, twin memory,
    and root cause analysis.

    Input
    -----
    world_state : dict
    simulation : dict
    twin_memory_data : dict (raw frequencies from TwinMemory.get_raw_frequencies())
    root_cause_analysis : dict | None

    Output
    ------
    PredictiveRiskAnalysis
    """

    def predict(
        self,
        world_state: dict[str, Any],
        simulation: dict[str, Any],
        twin_memory_data: dict[str, Any],
        root_cause_analysis: dict[str, Any] | None = None,
    ) -> PredictiveRiskAnalysis:
        """Produce deterministic risk predictions from available data."""
        analysis = PredictiveRiskAnalysis()

        assets = world_state.get("assets") or []
        entry_point = (
            world_state.get("entry_point")
            or (world_state.get("scenario_metadata") or {}).get("entry_point")
            or ""
        )
        attack_paths: list[list[str]] = world_state.get("attack_paths") or []

        asset_scores = self._score_assets(
            assets, entry_point, attack_paths, twin_memory_data
        )

        analysis.top_risk_assets = self._format_top_assets(asset_scores)
        analysis.highest_risk_asset = self._highest_risk_asset(asset_scores)
        analysis.predicted_next_target = self._predict_next_target(attack_paths)
        analysis.predicted_attack_path = self._predict_attack_path(
            attack_paths, twin_memory_data
        )
        analysis.predicted_attack_depth = self._predict_attack_depth(
            simulation, twin_memory_data
        )
        analysis.predicted_network_risk = self._predict_network_risk(asset_scores)
        analysis.confidence = self._compute_confidence(twin_memory_data)
        analysis.reasoning = self._build_reasoning(
            analysis, asset_scores, twin_memory_data
        )

        return analysis

    # ── asset scoring ─────────────────────────────────────────────

    def _score_assets(
        self,
        assets: list[dict[str, Any]],
        entry_point: str,
        attack_paths: list[list[str]],
        twin_memory: dict[str, Any],
    ) -> dict[str, float]:
        """Compute a risk score for each asset in the world state."""
        asset_freq: dict[str, int] = twin_memory.get("asset_attack_frequency") or {}
        path_freq: dict[str, int] = twin_memory.get("attack_path_frequency") or {}
        critical_freq: dict[str, int] = (
            twin_memory.get("critical_asset_impact_frequency") or {}
        )
        total_sims = max(twin_memory.get("simulation_count", 0), 1)

        # Count how often each asset appears across all attack paths (current)
        current_path_counts: dict[str, int] = {}
        for path in attack_paths:
            for node in path:
                current_path_counts[node] = current_path_counts.get(node, 0) + 1

        # Build adjacency for degree calculation
        adjacency: dict[str, set[str]] = {}
        for path in attack_paths:
            for i, node in enumerate(path):
                adjacency.setdefault(node, set())
                if i + 1 < len(path):
                    adjacency[node].add(path[i + 1])
                    adjacency.setdefault(path[i + 1], set()).add(node)

        scores: dict[str, float] = {}
        for asset in assets:
            asset_id = asset.get("id", "")
            if not asset_id:
                continue

            score = 0.0

            # Critical asset bonus
            if asset.get("critical", False):
                score += CRITICAL_WEIGHT

            # Entry point bonus
            if asset_id == entry_point:
                score += ENTRY_POINT_WEIGHT

            # Memory frequency (normalized)
            mem_freq = asset_freq.get(asset_id, 0)
            score += (mem_freq / total_sims) * MEMORY_FREQ_SCALE

            # Attack path frequency (current simulation)
            path_count = current_path_counts.get(asset_id, 0)
            if attack_paths:
                score += (path_count / len(attack_paths)) * ATTACK_PATH_FREQ_SCALE

            # Degree score
            degree = len(adjacency.get(asset_id, set()))
            score += degree * DEGREE_SCALE

            scores[asset_id] = round(score, 2)

        return scores

    def _format_top_assets(self, scores: dict[str, float]) -> list[dict[str, Any]]:
        """Return top 5 assets sorted by risk score descending."""
        sorted_assets = sorted(scores.items(), key=lambda x: -x[1])[:5]
        return [{"asset": aid, "risk_score": sc} for aid, sc in sorted_assets]

    def _highest_risk_asset(self, scores: dict[str, float]) -> str:
        """Return the asset with the highest risk score."""
        if not scores:
            return "No assets available"
        best = max(scores, key=scores.get)  # type: ignore[arg-type]
        return best

    # ── prediction helpers ────────────────────────────────────────

    def _predict_next_target(self, attack_paths: list[list[str]]) -> str:
        """Predict the next likely target based on latest attack path."""
        if not attack_paths:
            return "No prediction available"

        latest_path = attack_paths[-1]
        if len(latest_path) >= 2:
            return latest_path[-1]

        return "No prediction available"

    def _predict_attack_path(
        self,
        current_paths: list[list[str]],
        twin_memory: dict[str, Any],
    ) -> str:
        """Predict the most likely attack path.

        Prefers the most common path from twin memory; falls back to the
        longest current simulation path.
        """
        path_freq: dict[str, int] = twin_memory.get("attack_path_frequency") or {}
        if path_freq:
            best_path_str = max(path_freq, key=path_freq.get)  # type: ignore[arg-type]
            return best_path_str.replace(" -> ", " → ")

        if current_paths:
            longest = max(current_paths, key=len)
            return " → ".join(longest)

        return "No attack path predicted"

    def _predict_attack_depth(
        self,
        simulation: dict[str, Any],
        twin_memory: dict[str, Any],
    ) -> int:
        """Predict attack depth from historical average; fallback to current."""
        sim_count = twin_memory.get("simulation_count", 0)
        if sim_count > 0:
            path_freq: dict[str, int] = (
                twin_memory.get("attack_path_frequency") or {}
            )
            if path_freq:
                total_nodes = sum(
                    path.count(" -> ") + 1 for path in path_freq.keys()
                )
                avg_depth = total_nodes / len(path_freq)
                return max(1, round(avg_depth))

        return simulation.get("maximum_attack_depth", 0)

    def _predict_network_risk(self, scores: dict[str, float]) -> str:
        """Classify network risk based on highest asset score."""
        if not scores:
            return "LOW"
        max_score = max(scores.values())
        if max_score >= RISK_HIGH_THRESHOLD:
            return "HIGH"
        if max_score >= RISK_MEDIUM_THRESHOLD:
            return "MEDIUM"
        return "LOW"

    # ── confidence ────────────────────────────────────────────────

    def _compute_confidence(self, twin_memory: dict[str, Any]) -> float:
        """Deterministic confidence based on historical data richness."""
        sim_count = twin_memory.get("simulation_count", 0)
        path_freq: dict[str, int] = twin_memory.get("attack_path_frequency") or {}
        entry_freq: dict[str, int] = twin_memory.get("entry_point_frequency") or {}

        confidence = 0.3  # base

        # More simulations → higher confidence
        if sim_count >= 10:
            confidence += 0.25
        elif sim_count >= 5:
            confidence += 0.15
        elif sim_count >= 1:
            confidence += 0.05

        # Repeated attack paths → higher confidence
        if path_freq:
            max_path_freq = max(path_freq.values())
            if max_path_freq >= 3:
                confidence += 0.2
            elif max_path_freq >= 2:
                confidence += 0.1

        # Repeated entry points → higher confidence
        if entry_freq:
            max_ep_freq = max(entry_freq.values())
            if max_ep_freq >= 3:
                confidence += 0.15
            elif max_ep_freq >= 2:
                confidence += 0.05

        return round(min(confidence, 0.95), 2)

    # ── reasoning ─────────────────────────────────────────────────

    def _build_reasoning(
        self,
        analysis: PredictiveRiskAnalysis,
        scores: dict[str, float],
        twin_memory: dict[str, Any],
    ) -> str:
        """Generate a deterministic explanation of the prediction."""
        parts: list[str] = []

        asset = analysis.highest_risk_asset
        score = scores.get(asset, 0.0)
        sim_count = twin_memory.get("simulation_count", 0)

        if asset and asset != "No assets available":
            critical_freq: dict[str, int] = (
                twin_memory.get("critical_asset_impact_frequency") or {}
            )
            asset_freq: dict[str, int] = (
                twin_memory.get("asset_attack_frequency") or {}
            )

            reasons: list[str] = []
            if score >= CRITICAL_WEIGHT:
                reasons.append("it is a critical asset")
            if asset_freq.get(asset, 0) > 0:
                count = asset_freq[asset]
                reasons.append(
                    f"it has been compromised in {count} previous simulation(s)"
                )
            path_freq: dict[str, int] = (
                twin_memory.get("attack_path_frequency") or {}
            )
            if path_freq:
                best_path = max(path_freq, key=path_freq.get)  # type: ignore[arg-type]
                if asset in best_path:
                    reasons.append("it appears in the most common attack path")

            if reasons:
                parts.append(
                    f"{asset} has the highest predicted risk because "
                    + " and ".join(reasons)
                    + "."
                )
            else:
                parts.append(
                    f"{asset} has the highest predicted risk with a score of {score}."
                )
        else:
            parts.append("No asset risk predictions available.")

        if sim_count == 0:
            parts.append(
                "Confidence is low because no historical simulation data exists yet."
            )
        elif sim_count < 5:
            parts.append(
                f"Confidence is moderate based on {sim_count} historical simulation(s)."
            )
        else:
            parts.append(
                f"Confidence is high based on {sim_count} historical simulations."
            )

        return " ".join(parts)
