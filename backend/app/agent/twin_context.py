"""Semantic understanding layer for the Digital Twin.

Provides a ``TwinContext`` dataclass that holds a structured,
human-readable interpretation of the raw ``world_state`` dictionary.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TwinContext:
    """Structured, semantic summary of the digital-twin environment.

    Every field is derived deterministically from ``world_state`` —
    no LLM calls, no mutations, no side-effects.
    """

    critical_assets: list[dict[str, Any]] = field(default_factory=list)
    """Assets whose ``critical`` flag is ``True``."""

    entry_points: list[str] = field(default_factory=list)
    """Identified entry points into the network."""

    high_value_targets: list[str] = field(default_factory=list)
    """Named high-value targets extracted from the world state."""

    internet_facing_assets: list[str] = field(default_factory=list)
    """Assets that are exposed to the internet."""

    trust_boundaries: list[dict[str, Any]] = field(default_factory=list)
    """Explicit trust boundaries, zones, or perimeters."""

    network_segments: list[dict[str, Any]] = field(default_factory=list)
    """Network segments, subnets, or VLANs."""

    security_controls: list[dict[str, Any]] = field(default_factory=list)
    """Security controls, defences, or counter-measures."""

    observations: list[str] = field(default_factory=list)
    """Human-readable observations about the environment."""


def build_twin_context(world_state: dict) -> TwinContext:
    """Build a ``TwinContext`` from a raw world-state dictionary.

    This function performs deterministic, read-only extraction — it never
    calls an LLM and never modifies *world_state*.

    Parameters
    ----------
    world_state : dict
        The unmodified world-state dictionary supplied by the caller.

    Returns
    -------
    TwinContext
        A populated semantic context derived from *world_state*.
    """
    raw_assets = world_state.get("assets")
    assets: list[dict[str, Any]] = raw_assets if isinstance(raw_assets, list) else []

    # ------------------------------------------------------------------
    # Critical assets
    # ------------------------------------------------------------------
    critical_assets = [a for a in assets if a.get("critical") is True]

    # ------------------------------------------------------------------
    # Entry points
    # ------------------------------------------------------------------
    entry_points: list[str] = []
    explicit_entry = world_state.get("entry_point")
    if explicit_entry:
        entry_points.append(str(explicit_entry))

    # Assets whose name/type suggests internet exposure
    for asset in assets:
        aid = asset.get("id", "")
        if not aid:
            continue
        if isinstance(aid, str) and aid.lower() in ("internet", "wan", "public"):
            entry_points.append(aid)

    # ------------------------------------------------------------------
    # High-value targets
    # ------------------------------------------------------------------
    high_value_targets: list[str] = []
    explicit_target = world_state.get("target")
    if explicit_target:
        high_value_targets.append(str(explicit_target))
    for a in critical_assets:
        aid = a.get("id")
        if aid and str(aid) not in high_value_targets:
            high_value_targets.append(str(aid))

    # ------------------------------------------------------------------
    # Internet-facing assets
    # ------------------------------------------------------------------
    internet_facing_assets: list[str] = []
    ifa_raw = world_state.get("internet_facing_assets")
    if ifa_raw is not None:
        internet_facing_assets = list(ifa_raw) if isinstance(ifa_raw, (list, tuple)) else []
    else:
        for asset in assets:
            if (
                asset.get("is_public") is True
                or asset.get("exposed") is True
                or asset.get("internet_facing") is True
            ):
                aid = asset.get("id")
                if aid:
                    internet_facing_assets.append(str(aid))

    # ------------------------------------------------------------------
    # Trust boundaries
    # ------------------------------------------------------------------
    trust_boundaries: list[dict[str, Any]] = []
    for key in ("trust_boundaries", "zones", "trust_zones"):
        val = world_state.get(key)
        if isinstance(val, list):
            trust_boundaries.extend(val)
        elif isinstance(val, dict):
            trust_boundaries.append(val)

    # ------------------------------------------------------------------
    # Network segments
    # ------------------------------------------------------------------
    network_segments: list[dict[str, Any]] = []
    for key in ("network_segments", "segments", "subnets", "vlans"):
        val = world_state.get(key)
        if isinstance(val, list):
            network_segments.extend(val)
        elif isinstance(val, dict):
            network_segments.append(val)

    # ------------------------------------------------------------------
    # Security controls
    # ------------------------------------------------------------------
    security_controls: list[dict[str, Any]] = []
    for key in ("security_controls", "controls", "defenses", "security_measures"):
        val = world_state.get(key)
        if isinstance(val, list):
            security_controls.extend(val)
        elif isinstance(val, dict):
            security_controls.append(val)

    # ------------------------------------------------------------------
    # Observations
    # ------------------------------------------------------------------
    observations: list[str] = []

    total_assets = len(assets)
    observations.append(f"Network contains {total_assets} asset(s).")

    if critical_assets:
        names = [str(a.get("id", "?")) for a in critical_assets]
        observations.append(f"Critical asset(s): {', '.join(names)}.")
    else:
        observations.append("No critical assets flagged.")

    if entry_points:
        observations.append(f"Entry point(s): {', '.join(entry_points)}.")
    if high_value_targets:
        observations.append(f"High-value target(s): {', '.join(high_value_targets)}.")
    if internet_facing_assets:
        observations.append(
            f"Internet-facing asset(s): {', '.join(internet_facing_assets)}."
        )
    if trust_boundaries:
        observations.append(f"{len(trust_boundaries)} trust boundary/boundaries defined.")
    if network_segments:
        observations.append(f"{len(network_segments)} network segment(s) defined.")
    if security_controls:
        observations.append(f"{len(security_controls)} security control(s) defined.")

    return TwinContext(
        critical_assets=critical_assets,
        entry_points=entry_points,
        high_value_targets=high_value_targets,
        internet_facing_assets=internet_facing_assets,
        trust_boundaries=trust_boundaries,
        network_segments=network_segments,
        security_controls=security_controls,
        observations=observations,
    )
