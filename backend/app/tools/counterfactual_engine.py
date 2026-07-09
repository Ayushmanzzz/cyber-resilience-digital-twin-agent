"""Counterfactual Analysis Engine.

Clones the current ``world_state``, applies a hypothetical change,
re-runs the existing agent pipeline, and compares baseline vs modified
results.

Supported changes for this sprint:

* ``enable_mfa`` – add MFA to security controls.
* ``disable_asset`` – remove an asset from the network.
* ``block_connection`` – remove the edge between two assets.
* ``isolate_asset`` – remove all edges to / from an asset.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from app.agent.agent import DigitalTwinAgent


def _without_graph(ws: dict) -> dict:
    """Return a deep copy of *ws* with the internal ``graph`` key removed."""
    cp = deepcopy(ws)
    cp.pop("graph", None)
    return cp


def _apply_enable_mfa(ws: dict) -> None:
    controls: list[dict] = ws.setdefault("security_controls", [])
    mfa_keys = {"mfa", "multi-factor", "multi_factor", "multifactor"}
    if not any(
        c.get("name", "").lower().replace("-", "_").replace(" ", "_") in mfa_keys
        for c in controls
    ):
        controls.append({"name": "MFA", "type": "authentication", "status": "enabled"})


def _apply_disable_asset(ws: dict, target: str) -> None:
    if not target:
        return
    assets: list[dict] = ws.get("assets", [])
    ws["assets"] = [a for a in assets if a.get("id") != target]


def _apply_block_connection(ws: dict, source: str, target: str) -> None:
    if not source or not target:
        return
    for asset in ws.get("assets", []):
        if asset.get("id") == source:
            conns: list[str] = asset.get("connected_to", [])
            if target in conns:
                conns.remove(target)


def _apply_isolate_asset(ws: dict, target: str) -> None:
    if not target:
        return
    for asset in ws.get("assets", []):
        if asset.get("id") == target:
            asset["connected_to"] = []
        else:
            conns = asset.get("connected_to", [])
            if target in conns:
                conns.remove(target)


_APPLY_FN: dict[str, Any] = {
    "enable_mfa": lambda ws, c: _apply_enable_mfa(ws),
    "disable_asset": lambda ws, c: _apply_disable_asset(ws, c.get("target_asset", "")),
    "block_connection": lambda ws, c: _apply_block_connection(
        ws, c.get("source_asset", ""), c.get("target_connection", "")
    ),
    "isolate_asset": lambda ws, c: _apply_isolate_asset(ws, c.get("target_asset", "")),
}


def _extract_metrics(ws: dict) -> dict[str, Any]:
    """Pull comparison-relevant fields from a completed agent world_state."""
    sim = ws.get("simulation", {})
    ev = ws.get("evaluation", {})
    return {
        "overall_risk": ev.get("overall_risk", ""),
        "confidence": ev.get("confidence", 0.0),
        "total_assets_impacted": sim.get("total_assets_impacted", 0),
        "maximum_attack_depth": sim.get("maximum_attack_depth", 0),
        "critical_assets_impacted": sim.get("critical_assets_impacted", 0),
        "best_strategy": ev.get("best_strategy"),
    }


def run_counterfactual(
    mission: str,
    world_state: dict,
    change: dict[str, Any],
) -> dict[str, Any]:
    """Run baseline and counterfactual simulations and return a comparison.

    Returns
    -------
    dict with keys ``baseline``, ``counterfactual``, ``comparison``.
    """
    agent = DigitalTwinAgent()

    # ── Baseline ──────────────────────────────────────────────────────
    baseline_state = agent.run(mission=mission, world_state=_without_graph(world_state))
    baseline_metrics = _extract_metrics(baseline_state["world_state"])

    # ── Counterfactual ─────────────────────────────────────────────────
    cf_ws = _without_graph(world_state)
    apply_fn = _APPLY_FN.get(change.get("change_type", ""))
    if apply_fn:
        apply_fn(cf_ws, change)

    cf_state = agent.run(mission=mission, world_state=cf_ws)
    cf_metrics = _extract_metrics(cf_state["world_state"])

    # ── Comparison ─────────────────────────────────────────────────────
    b_impacted = baseline_metrics["total_assets_impacted"] or 0
    c_impacted = cf_metrics["total_assets_impacted"] or 0
    b_critical = baseline_metrics["critical_assets_impacted"] or 0
    c_critical = cf_metrics["critical_assets_impacted"] or 0

    comparison = {
        "risk_before": baseline_metrics["overall_risk"],
        "risk_after": cf_metrics["overall_risk"],
        "assets_impacted_before": b_impacted,
        "assets_impacted_after": c_impacted,
        "maximum_depth_before": baseline_metrics["maximum_attack_depth"] or 0,
        "maximum_depth_after": cf_metrics["maximum_attack_depth"] or 0,
        "critical_assets_saved": max(0, b_critical - c_critical),
        "recommended_strategy": (
            cf_metrics["best_strategy"]["name"]
            if cf_metrics.get("best_strategy")
            else None
        ),
    }

    return {
        "baseline": baseline_metrics,
        "counterfactual": cf_metrics,
        "comparison": comparison,
    }
