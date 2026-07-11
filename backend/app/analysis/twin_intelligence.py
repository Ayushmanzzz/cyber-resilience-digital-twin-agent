"""Twin Intelligence Engine for the Cyber Resilience Digital Twin Agent.

Discovers patterns from historical knowledge stored in Twin Memory and
surfaces organizational cyber intelligence.  This is NOT prediction and
NOT simulation — it is deterministic pattern discovery from historical
evidence.  No LLM calls, no randomness.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("twin_intelligence")

# ── Maximum insights returned ───────────────────────────────────────
MAX_INSIGHTS = 8

# ── Severity thresholds (based on frequency ratio) ──────────────────
_SEVERITY_HIGH_RATIO = 0.5
_SEVERITY_MEDIUM_RATIO = 0.3

# ── All known attack models ─────────────────────────────────────────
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


@dataclass
class TwinInsight:
    """A single discovered insight from Twin Memory history.

    Every field is derived deterministically — never hallucinated.
    """

    id: str = ""
    category: str = ""
    title: str = ""
    description: str = ""
    severity: str = "LOW"
    confidence: float = 0.0
    supporting_evidence: str = ""
    recommendation: str = ""


class TwinIntelligenceEngine:
    """Discovers patterns and surfaces insights from Twin Memory history.

    Input
    -----
    twin_memory_data : dict   (raw frequencies from TwinMemory.get_raw_frequencies())
    predictive_risk : dict | None
    root_cause_analysis : dict | None
    experiment_recommendations : list[dict] | None

    Output
    ------
    list[TwinInsight]   (max 8, sorted by confidence desc)
    """

    def generate(
        self,
        twin_memory_data: dict[str, Any],
        predictive_risk: dict[str, Any] | None = None,
        root_cause_analysis: dict[str, Any] | None = None,
        experiment_recommendations: list[dict] | None = None,
    ) -> list[TwinInsight]:
        """Produce deterministic insights from historical evidence."""
        candidates: list[TwinInsight] = []

        candidates.extend(self._attack_pattern_insights(twin_memory_data))
        candidates.extend(self._critical_asset_insights(twin_memory_data))
        candidates.extend(self._entry_point_insights(twin_memory_data))
        candidates.extend(self._mitigation_insights(twin_memory_data))
        candidates.extend(self._attack_model_insights(twin_memory_data))
        candidates.extend(self._coverage_insights(twin_memory_data))

        # Deduplicate by id, keeping first occurrence
        seen_ids: set[str] = set()
        unique: list[TwinInsight] = []
        for insight in candidates:
            if insight.id not in seen_ids:
                seen_ids.add(insight.id)
                unique.append(insight)

        # Sort by confidence descending, then truncate
        unique.sort(key=lambda i: -i.confidence)

        return unique[:MAX_INSIGHTS]

    # ── insight generators ─────────────────────────────────────────

    def _attack_pattern_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect repeated attack paths that appear significantly more often."""
        path_freq: dict[str, int] = tm.get("attack_path_frequency") or {}
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0 or not path_freq:
            return []

        # Find the most common path
        best_path = max(path_freq, key=path_freq.get)  # type: ignore[arg-type]
        best_count = path_freq[best_path]

        # It must appear in at least 30% of simulations and at least 2 times
        if best_count < 2 or (best_count / max(sim_count, 1)) < _SEVERITY_MEDIUM_RATIO:
            return []

        severity = self._severity_from_ratio(best_count, sim_count)
        confidence = self._confidence_from_frequency(best_count, sim_count)

        readable_path = best_path.replace(" -> ", " → ")

        return [
            TwinInsight(
                id="attack_pattern_repeated",
                category="ATTACK_PATTERN",
                title="Repeated Attack Pattern Detected",
                description=(
                    f"The attack path {readable_path} has appeared in "
                    f"{best_count} previous simulations."
                ),
                severity=severity,
                confidence=confidence,
                supporting_evidence=f"Observed in {best_count} of {sim_count} simulations.",
                recommendation="Prioritize network segmentation to break this path.",
            )
        ]

    def _critical_asset_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect critical assets that are repeatedly compromised."""
        crit_freq: dict[str, int] = (
            tm.get("critical_asset_impact_frequency") or {}
        )
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0 or not crit_freq:
            return []

        # Find the most impacted critical asset
        best_asset = max(crit_freq, key=crit_freq.get)  # type: ignore[arg-type]
        best_count = crit_freq[best_asset]

        if best_count < 2:
            return []

        severity = self._severity_from_ratio(best_count, sim_count)
        confidence = self._confidence_from_frequency(best_count, sim_count)

        return [
            TwinInsight(
                id=f"critical_asset_frequent_{best_asset}",
                category="CRITICAL_ASSET",
                title="Critical Asset Frequently Compromised",
                description=(
                    f"Critical asset '{best_asset}' has been compromised in "
                    f"{best_count} previous simulations."
                ),
                severity=severity,
                confidence=confidence,
                supporting_evidence=(
                    f"Compromised in {best_count} of {sim_count} simulations."
                ),
                recommendation=(
                    f"Implement additional controls around '{best_asset}' — "
                    f"consider micro-segmentation and enhanced monitoring."
                ),
            )
        ]

    def _entry_point_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect the most commonly exploited entry point."""
        ep_freq: dict[str, int] = tm.get("entry_point_frequency") or {}
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0 or not ep_freq:
            return []

        best_ep = max(ep_freq, key=ep_freq.get)  # type: ignore[arg-type]
        best_count = ep_freq[best_ep]

        if best_count < 2:
            return []

        severity = self._severity_from_ratio(best_count, sim_count)
        confidence = self._confidence_from_frequency(best_count, sim_count)

        return [
            TwinInsight(
                id=f"entry_point_primary_{best_ep}",
                category="ENTRY_POINT",
                title="Primary Entry Point Identified",
                description=(
                    f"Asset '{best_ep}' has been used as the attack entry point "
                    f"in {best_count} previous simulations."
                ),
                severity=severity,
                confidence=confidence,
                supporting_evidence=(
                    f"Used as entry point in {best_count} of {sim_count} simulations."
                ),
                recommendation=(
                    f"Strengthen perimeter controls on '{best_ep}' — "
                    f"consider MFA, intrusion detection, and access restrictions."
                ),
            )
        ]

    def _mitigation_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect the most consistently recommended mitigation."""
        mit_freq: dict[str, int] = tm.get("mitigation_frequency") or {}
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0 or not mit_freq:
            return []

        best_mit = max(mit_freq, key=mit_freq.get)  # type: ignore[arg-type]
        best_count = mit_freq[best_mit]

        if best_count < 2:
            return []

        severity = self._severity_from_ratio(best_count, sim_count)
        confidence = self._confidence_from_frequency(best_count, sim_count)

        return [
            TwinInsight(
                id=f"mitigation_effective_{best_mit}",
                category="MITIGATION",
                title="Most Effective Mitigation",
                description=(
                    f"The mitigation '{best_mit}' has been recommended in "
                    f"{best_count} previous simulations."
                ),
                severity=severity,
                confidence=confidence,
                supporting_evidence=(
                    f"Recommended in {best_count} of {sim_count} simulations."
                ),
                recommendation=f"Prioritize implementation of '{best_mit}' for maximum risk reduction.",
            )
        ]

    def _attack_model_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect the dominant attack model in simulations."""
        model_freq: dict[str, int] = tm.get("attack_model_frequency") or {}
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0 or not model_freq:
            return []

        best_model = max(model_freq, key=model_freq.get)  # type: ignore[arg-type]
        best_count = model_freq[best_model]

        if best_count < 2:
            return []

        severity = self._severity_from_ratio(best_count, sim_count)
        confidence = self._confidence_from_frequency(best_count, sim_count)

        readable_model = best_model.replace("_", " ")

        return [
            TwinInsight(
                id=f"attack_model_dominant_{best_model}",
                category="ATTACK_MODEL",
                title="Dominant Threat Model",
                description=(
                    f"The '{readable_model}' attack model has been used in "
                    f"{best_count} previous simulations."
                ),
                severity=severity,
                confidence=confidence,
                supporting_evidence=(
                    f"Observed in {best_count} of {sim_count} simulations."
                ),
                recommendation=(
                    f"Focus defensive controls on {readable_model} techniques — "
                    f"review detection rules and incident response procedures."
                ),
            )
        ]

    def _coverage_insights(
        self, tm: dict[str, Any]
    ) -> list[TwinInsight]:
        """Detect coverage gaps in attack model testing."""
        model_freq: dict[str, int] = tm.get("attack_model_frequency") or {}
        sim_count = tm.get("simulation_count", 0)

        if sim_count == 0:
            return []

        untested = [m for m in _ALL_ATTACK_MODELS if model_freq.get(m, 0) == 0]

        if len(untested) < 2:
            return []

        confidence = self._confidence_from_coverage(untested, sim_count)
        models_display = ", ".join(m.replace("_", " ") for m in untested[:3])
        if len(untested) > 3:
            models_display += f" and {len(untested) - 3} more"

        return [
            TwinInsight(
                id="coverage_gap_models",
                category="COVERAGE",
                title="Coverage Gap",
                description=(
                    f"{len(untested)} attack models have never been simulated: "
                    f"{models_display}."
                ),
                severity="MEDIUM",
                confidence=confidence,
                supporting_evidence=(
                    f"{len(untested)} of {len(_ALL_ATTACK_MODELS)} attack models "
                    f"are untested across {sim_count} simulations."
                ),
                recommendation="Run simulations using untested attack models to improve coverage.",
            )
        ]

    # ── helpers ─────────────────────────────────────────────────────

    def _severity_from_ratio(self, count: int, total: int) -> str:
        """Derive severity from frequency ratio."""
        ratio = count / max(total, 1)
        if ratio >= _SEVERITY_HIGH_RATIO:
            return "HIGH"
        if ratio >= _SEVERITY_MEDIUM_RATIO:
            return "MEDIUM"
        return "LOW"

    def _confidence_from_frequency(self, count: int, total: int) -> float:
        """Deterministic confidence based on observation frequency."""
        confidence = 0.3  # base

        # More simulations → higher confidence
        if total >= 10:
            confidence += 0.3
        elif total >= 5:
            confidence += 0.2
        elif total >= 1:
            confidence += 0.1

        # Higher frequency ratio → higher confidence
        ratio = count / max(total, 1)
        if ratio >= 0.7:
            confidence += 0.25
        elif ratio >= 0.5:
            confidence += 0.15
        elif ratio >= 0.3:
            confidence += 0.1

        return round(min(confidence, 0.95), 2)

    def _confidence_from_coverage(self, untested: list[str], total: int) -> float:
        """Confidence for coverage gap insight."""
        confidence = 0.3

        if total >= 5:
            confidence += 0.2
        elif total >= 1:
            confidence += 0.1

        # More untested models → higher confidence in the gap
        gap_ratio = len(untested) / len(_ALL_ATTACK_MODELS)
        if gap_ratio >= 0.5:
            confidence += 0.2
        elif gap_ratio >= 0.3:
            confidence += 0.1

        return round(min(confidence, 0.95), 2)
