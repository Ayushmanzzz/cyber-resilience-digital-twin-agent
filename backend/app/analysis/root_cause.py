"""Root Cause Analysis Engine for the Cyber Resilience Digital Twin Agent.

Deterministically analyses why an attack succeeded based on simulation data,
containment analysis, and network context.  No LLM calls, no randomness.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("root_cause")


@dataclass
class RootCauseAnalysis:
    """Structured explanation of why an attack succeeded.

    Every field is derived deterministically from available data —
    never hallucinated.
    """

    attack_model: str = ""
    entry_point: str = ""
    target_asset: str = ""
    primary_attack_path: str = ""
    attack_depth: int = 0
    assets_compromised: int = 0
    critical_assets_compromised: int = 0
    root_causes: list[str] = field(default_factory=list)
    failed_controls: list[str] = field(default_factory=list)
    recommended_priorities: list[str] = field(default_factory=list)
    attack_summary: str = ""
    narrative: str = ""


class RootCauseAnalyzer:
    """Analyses world state, simulation, and containment data to determine
    root causes for attack success.

    Input
    -----
    world_state : dict
    simulation : dict
    containment_analysis : dict
    attack_model : str

    Output
    ------
    RootCauseAnalysis
    """

    def analyze(
        self,
        world_state: dict[str, Any],
        simulation: dict[str, Any],
        containment_analysis: dict[str, Any],
        attack_model: str,
    ) -> RootCauseAnalysis:
        """Produce a deterministic root cause analysis from available data."""
        analysis = RootCauseAnalysis(attack_model=attack_model)

        analysis.entry_point = self._extract_entry_point(world_state)
        analysis.target_asset = self._extract_target(world_state)
        analysis.attack_depth = simulation.get("maximum_attack_depth", 0)
        analysis.assets_compromised = simulation.get("total_assets_impacted", 0)
        analysis.critical_assets_compromised = simulation.get("critical_assets_impacted", 0)

        attack_paths: list[list[str]] = world_state.get("attack_paths") or []
        analysis.primary_attack_path = self._determine_primary_path(attack_paths)

        analysis.root_causes = self._identify_root_causes(
            world_state, simulation, containment_analysis
        )
        analysis.failed_controls = self._identify_failed_controls(
            world_state, simulation, containment_analysis
        )
        analysis.recommended_priorities = self._build_priorities(
            containment_analysis
        )

        analysis.attack_summary = self._build_summary(analysis)
        analysis.narrative = self._build_narrative(analysis)

        return analysis

    # ── extraction helpers ────────────────────────────────────────

    def _extract_entry_point(self, world_state: dict[str, Any]) -> str:
        return (
            world_state.get("entry_point")
            or (world_state.get("scenario_metadata") or {}).get("entry_point")
            or ""
        )

    def _extract_target(self, world_state: dict[str, Any]) -> str:
        return world_state.get("target") or ""

    def _determine_primary_path(self, attack_paths: list[list[str]]) -> str:
        if not attack_paths:
            return "No attack path identified"
        longest = max(attack_paths, key=len)
        return " → ".join(longest)

    # ── root cause identification ─────────────────────────────────

    def _identify_root_causes(
        self,
        world_state: dict[str, Any],
        simulation: dict[str, Any],
        containment_analysis: dict[str, Any],
    ) -> list[str]:
        causes: list[str] = []

        attack_depth = simulation.get("maximum_attack_depth", 0)
        if attack_depth > 2:
            causes.append(
                "Attack propagated across multiple assets before containment."
            )

        critical_impacted = simulation.get("critical_assets_impacted", 0)
        if critical_impacted > 0:
            causes.append("Critical assets remained reachable.")

        security_controls = self._get_security_controls(world_state)
        if not security_controls:
            causes.append("No preventive security controls are defined.")

        network_segments = self._get_network_segments(world_state)
        if not network_segments:
            causes.append("Network segmentation is absent.")

        return causes

    def _identify_failed_controls(
        self,
        world_state: dict[str, Any],
        simulation: dict[str, Any],
        containment_analysis: dict[str, Any],
    ) -> list[str]:
        failed: list[str] = []
        raw_timelines = simulation.get("timelines") or []
        flat_timelines: list[dict] = []
        for entry in raw_timelines:
            if isinstance(entry, list):
                flat_timelines.extend(entry)
            elif isinstance(entry, dict):
                flat_timelines.append(entry)
        compromised_assets = {t.get("asset") for t in flat_timelines if t.get("asset")}

        strategies: list[dict] = containment_analysis.get("strategies") or []
        for strategy in strategies:
            name = strategy.get("name", "")
            if name == "Enable MFA" and compromised_assets:
                failed.append("MFA was not enforced on entry points.")
            elif name == "Block Lateral Movement" and simulation.get("maximum_attack_depth", 0) > 1:
                failed.append("Lateral movement controls failed to contain propagation.")
            elif name == "Network Segmentation":
                segments = self._get_network_segments(world_state)
                if not segments:
                    failed.append("Network segmentation was not implemented.")
            elif name == "Disable Compromised Endpoint" and compromised_assets:
                failed.append("Compromised endpoints were not isolated in time.")

        if not failed:
            security_controls = self._get_security_controls(world_state)
            if not security_controls:
                failed.append("No security controls were configured.")

        return failed

    def _get_security_controls(self, world_state: dict[str, Any]) -> list[dict[str, Any]]:
        for key in ("security_controls", "controls", "defenses", "security_measures"):
            val = world_state.get(key)
            if isinstance(val, list) and val:
                return val
            if isinstance(val, dict) and val:
                return [val]
        return []

    def _get_network_segments(self, world_state: dict[str, Any]) -> list[dict[str, Any]]:
        for key in ("network_segments", "segments", "subnets", "vlans"):
            val = world_state.get(key)
            if isinstance(val, list) and val:
                return val
            if isinstance(val, dict) and val:
                return [val]
        return []

    # ── priority builder ──────────────────────────────────────────

    def _build_priorities(self, containment_analysis: dict[str, Any]) -> list[str]:
        priorities: list[str] = []

        best = containment_analysis.get("best_strategy")
        if best and isinstance(best, dict):
            name = best.get("name")
            if name:
                priorities.append(name)

        strategies: list[dict] = containment_analysis.get("strategies") or []
        for strategy in strategies:
            name = strategy.get("name", "")
            if name and name not in priorities:
                priorities.append(name)

        defaults = ["Enable MFA", "Block Lateral Movement", "Introduce Network Segmentation"]
        for d in defaults:
            if d not in priorities:
                priorities.append(d)

        return priorities

    # ── text generation ───────────────────────────────────────────

    def _build_summary(self, analysis: RootCauseAnalysis) -> str:
        parts: list[str] = []
        if analysis.attack_model:
            parts.append(f"Attack model: {analysis.attack_model.replace('_', ' ')}.")
        if analysis.assets_compromised > 0:
            parts.append(f"{analysis.assets_compromised} asset(s) compromised.")
        if analysis.critical_assets_compromised > 0:
            parts.append(f"{analysis.critical_assets_compromised} critical asset(s) impacted.")
        if analysis.attack_depth > 0:
            parts.append(f"Maximum attack depth: {analysis.attack_depth}.")
        root_count = len(analysis.root_causes)
        if root_count > 0:
            parts.append(f"{root_count} root cause(s) identified.")
        if not parts:
            parts.append("Insufficient data for root cause summary.")
        return " ".join(parts)

    def _build_narrative(self, analysis: RootCauseAnalysis) -> str:
        ep = analysis.entry_point or "an unknown entry point"
        path_display = (
            analysis.primary_attack_path
            if analysis.primary_attack_path != "No attack path identified"
            else "no identifiable path"
        )

        assets_word = "asset" if analysis.assets_compromised == 1 else "assets"
        crit_word = "asset" if analysis.critical_assets_compromised == 1 else "assets"

        narrative_parts: list[str] = [
            f"The attacker entered through {ep} and traversed the attack path {path_display}.",
            f"The attack compromised {analysis.assets_compromised} {assets_word}"
            f" including {analysis.critical_assets_compromised} critical {crit_word}.",
        ]

        if "Network segmentation is absent." in analysis.root_causes:
            narrative_parts.append(
                "The absence of network segmentation and preventive controls allowed propagation."
            )

        best = analysis.recommended_priorities[0] if analysis.recommended_priorities else None
        if best:
            narrative_parts.append(
                f"Implementing {best} would significantly reduce attack progression."
            )

        return " ".join(narrative_parts)
