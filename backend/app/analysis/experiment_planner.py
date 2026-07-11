"""Autonomous Experiment Planner for the Cyber Resilience Digital Twin Agent.

Deterministically recommends the next experiments to perform based on twin
memory, predictive risk analysis, root cause analysis, and world state.
No LLM calls, no randomness — the Twin becomes an active analyst.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("experiment_planner")

# ── Maximum recommendations ─────────────────────────────────────────
MAX_RECOMMENDATIONS = 5

# ── All known attack models in the registry ─────────────────────────
_ALL_ATTACK_MODELS = [
    "credential_theft",
    "lateral_movement",
    "ransomware",
    "supply_chain",
    "zero_day",
    "phishing",
    "insider_threat",
    "ddos",
]

# ── Risk label thresholds (based on highest asset risk score) ────────
_RISK_HIGH = 6.0
_RISK_MEDIUM = 3.0


@dataclass
class ExperimentRecommendation:
    """A single recommended experiment for the Twin to perform next.

    Every field is derived deterministically — never hallucinated.
    """

    title: str = ""
    description: str = ""
    priority: str = "LOW"
    reason: str = ""
    recommended_attack_model: str = ""
    recommended_entry_point: str = ""
    expected_learning: str = ""
    estimated_risk: str = "LOW"


class ExperimentPlanner:
    """Recommends the next experiments based on gaps in Twin Memory,
    predictive risk insights, root cause findings, and world state.

    Input
    -----
    twin_memory_data : dict   (raw frequencies from TwinMemory.get_raw_frequencies())
    predictive_risk : dict | None
    root_cause_analysis : dict | None
    world_state : dict

    Output
    ------
    list[ExperimentRecommendation]   (max 5)
    """

    def plan(
        self,
        twin_memory_data: dict[str, Any],
        predictive_risk: dict[str, Any] | None = None,
        root_cause_analysis: dict[str, Any] | None = None,
        world_state: dict[str, Any] | None = None,
    ) -> list[ExperimentRecommendation]:
        """Produce deterministic experiment recommendations."""
        world_state = world_state or {}
        candidates: list[ExperimentRecommendation] = []

        candidates.extend(self._untested_attack_models(twin_memory_data))
        candidates.extend(self._unattacked_critical_assets(world_state, twin_memory_data))
        candidates.extend(self._untested_entry_points(world_state, predictive_risk, twin_memory_data))
        candidates.extend(self._unsimulated_predicted_paths(predictive_risk, twin_memory_data))
        candidates.extend(self._root_cause_followups(root_cause_analysis, world_state, twin_memory_data))

        # Deduplicate by title, keeping first occurrence (highest priority)
        seen_titles: set[str] = set()
        unique: list[ExperimentRecommendation] = []
        for rec in candidates:
            if rec.title not in seen_titles:
                seen_titles.add(rec.title)
                unique.append(rec)

        # Sort by priority rank, then truncate
        priority_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        unique.sort(key=lambda r: priority_rank.get(r.priority, 2))

        return unique[:MAX_RECOMMENDATIONS]

    # ── candidate generators ───────────────────────────────────────

    def _untested_attack_models(
        self, twin_memory: dict[str, Any]
    ) -> list[ExperimentRecommendation]:
        """Recommend experiments for attack models never tested."""
        tested: dict[str, int] = twin_memory.get("attack_model_frequency") or {}
        recs: list[ExperimentRecommendation] = []

        for model in _ALL_ATTACK_MODELS:
            if tested.get(model, 0) == 0:
                recs.append(
                    ExperimentRecommendation(
                        title=f"Test {model.replace('_', ' ')} attack model",
                        description=(
                            f"The {model.replace('_', ' ')} attack model has never been "
                            f"simulated. Running this experiment fills a gap in coverage."
                        ),
                        priority="HIGH",
                        reason=f"Attack model '{model}' has zero simulations in Twin Memory.",
                        recommended_attack_model=model,
                        recommended_entry_point=self._best_entry_point(twin_memory),
                        expected_learning=(
                            f"Validates whether {model.replace('_', ' ')} techniques can "
                            f"compromise the current network topology."
                        ),
                        estimated_risk="MEDIUM",
                    )
                )

        return recs

    def _unattacked_critical_assets(
        self,
        world_state: dict[str, Any],
        twin_memory: dict[str, Any],
    ) -> list[ExperimentRecommendation]:
        """Recommend targeting critical assets never attacked."""
        critical_freq: dict[str, int] = (
            twin_memory.get("critical_asset_impact_frequency") or {}
        )
        assets = world_state.get("assets") or []
        recs: list[ExperimentRecommendation] = []

        for asset in assets:
            if not asset.get("critical", False):
                continue
            asset_id = asset.get("id", "")
            if not asset_id:
                continue
            if critical_freq.get(asset_id, 0) == 0:
                recs.append(
                    ExperimentRecommendation(
                        title=f"Target critical asset: {asset_id}",
                        description=(
                            f"Critical asset '{asset_id}' has never been compromised in "
                            f"any simulation. This experiment tests its resilience."
                        ),
                        priority="HIGH",
                        reason=(
                            f"Critical asset '{asset_id}' has zero impact records in "
                            f"Twin Memory."
                        ),
                        recommended_attack_model=self._best_attack_model(twin_memory),
                        recommended_entry_point=asset_id,
                        expected_learning=(
                            f"Determines whether '{asset_id}' can be reached and "
                            f"compromised from a realistic entry point."
                        ),
                        estimated_risk="HIGH",
                    )
                )

        return recs

    def _untested_entry_points(
        self,
        world_state: dict[str, Any],
        predictive_risk: dict[str, Any] | None,
        twin_memory: dict[str, Any],
    ) -> list[ExperimentRecommendation]:
        """Recommend using the highest-risk asset as entry point if never tested."""
        entry_freq: dict[str, int] = twin_memory.get("entry_point_frequency") or {}
        highest_risk = ""
        if predictive_risk:
            highest_risk = predictive_risk.get("highest_risk_asset", "")

        if not highest_risk or highest_risk == "No assets available":
            return []

        if entry_freq.get(highest_risk, 0) > 0:
            return []

        return [
            ExperimentRecommendation(
                title=f"Use {highest_risk} as entry point",
                description=(
                    f"The highest-risk asset '{highest_risk}' has never been used as an "
                    f"attack entry point. Testing from this position reveals internal "
                    f"exposure."
                ),
                priority="MEDIUM",
                reason=(
                    f"Asset '{highest_risk}' is the predicted highest-risk asset but "
                    f"has never been an entry point."
                ),
                recommended_attack_model=self._best_attack_model(twin_memory),
                recommended_entry_point=highest_risk,
                expected_learning=(
                    f"Reveals lateral movement paths and privilege escalation "
                    f"opportunities when attacking from '{highest_risk}'."
                ),
                estimated_risk="HIGH",
            )
        ]

    def _unsimulated_predicted_paths(
        self,
        predictive_risk: dict[str, Any] | None,
        twin_memory: dict[str, Any],
    ) -> list[ExperimentRecommendation]:
        """Recommend simulating predicted attack paths never tested."""
        if not predictive_risk:
            return []

        predicted_path = predictive_risk.get("predicted_attack_path", "")
        if not predicted_path or predicted_path == "No attack path predicted":
            return []

        path_freq: dict[str, int] = twin_memory.get("attack_path_frequency") or {}
        # Normalize to match twin memory format
        normalized = predicted_path.replace(" → ", " -> ")
        if path_freq.get(normalized, 0) > 0:
            return []

        parts = [p.strip() for p in predicted_path.split("→")]
        entry = parts[0] if parts else ""

        return [
            ExperimentRecommendation(
                title="Validate predicted attack path",
                description=(
                    f"The predicted attack path '{predicted_path}' has never been "
                    f"simulated. Running it validates the predictive model."
                ),
                priority="MEDIUM",
                reason="Predicted attack path has zero simulations in Twin Memory.",
                recommended_attack_model=self._best_attack_model(twin_memory),
                recommended_entry_point=entry,
                expected_learning=(
                    f"Confirms whether the predicted path '{predicted_path}' is "
                    f"exploitable and whether current controls can detect it."
                ),
                estimated_risk="MEDIUM",
            )
        ]

    def _root_cause_followups(
        self,
        root_cause_analysis: dict[str, Any] | None,
        world_state: dict[str, Any],
        twin_memory: dict[str, Any],
    ) -> list[ExperimentRecommendation]:
        """Recommend follow-up experiments based on root cause findings."""
        if not root_cause_analysis:
            return []

        recs: list[ExperimentRecommendation] = []

        # If critical assets were compromised, test controls around them
        crit_compromised = root_cause_analysis.get("critical_assets_compromised", 0)
        if crit_compromised > 0:
            target = root_cause_analysis.get("target_asset", "")
            recs.append(
                ExperimentRecommendation(
                    title="Test containment for critical asset recovery",
                    description=(
                        f"The previous attack compromised {crit_compromised} critical "
                        f"asset(s). This experiment tests whether containment controls "
                        f"can limit blast radius."
                    ),
                    priority="MEDIUM",
                    reason=(
                        f"Root cause analysis found {crit_compromised} critical asset(s) "
                        f"compromised — containment effectiveness is unverified."
                    ),
                    recommended_attack_model=root_cause_analysis.get("attack_model", ""),
                    recommended_entry_point=(
                        root_cause_analysis.get("entry_point", "")
                    ),
                    expected_learning=(
                        "Validates whether network segmentation and endpoint isolation "
                        "can prevent critical asset compromise under the same attack."
                    ),
                    estimated_risk="HIGH",
                )
            )

        # If attack depth was high, test lateral movement controls
        attack_depth = root_cause_analysis.get("attack_depth", 0)
        if attack_depth > 2:
            recs.append(
                ExperimentRecommendation(
                    title="Test lateral movement blocking at depth",
                    description=(
                        f"The last attack propagated {attack_depth} hops deep. This "
                        f"experiment tests whether lateral movement controls can "
                        f"truncate the attack chain."
                    ),
                    priority="LOW",
                    reason=(
                        f"Attack depth of {attack_depth} exceeds threshold — lateral "
                        f"movement controls may be insufficient."
                    ),
                    recommended_attack_model=root_cause_analysis.get("attack_model", ""),
                    recommended_entry_point=(
                        root_cause_analysis.get("entry_point", "")
                    ),
                    expected_learning=(
                        "Determines whether implementing stricter network segmentation "
                        "and host-based firewalls can reduce attack depth."
                    ),
                    estimated_risk="MEDIUM",
                )
            )

        return recs

    # ── helpers ─────────────────────────────────────────────────────

    def _best_attack_model(self, twin_memory: dict[str, Any]) -> str:
        """Return the least-tested attack model, or the first untested one."""
        freq: dict[str, int] = twin_memory.get("attack_model_frequency") or {}
        untested = [m for m in _ALL_ATTACK_MODELS if freq.get(m, 0) == 0]
        if untested:
            return untested[0]
        if freq:
            return min(freq, key=freq.get)  # type: ignore[arg-type]
        return _ALL_ATTACK_MODELS[0]

    def _best_entry_point(self, twin_memory: dict[str, Any]) -> str:
        """Return the most common entry point from memory, or empty string."""
        freq: dict[str, int] = twin_memory.get("entry_point_frequency") or {}
        if freq:
            return max(freq, key=freq.get)  # type: ignore[arg-type]
        return ""
