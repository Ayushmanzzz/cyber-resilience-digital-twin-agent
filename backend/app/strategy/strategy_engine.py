from __future__ import annotations

from typing import Any

_EFFORT_ORDER = {"Low": 0, "Medium": 1, "High": 2}
_RISK_ORDER = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}


def _risk_str(k: int) -> str:
    return ["LOW", "MEDIUM", "HIGH"][min(k, 2)]


def _freq_summary(
    freqs: dict[str, int], top_n: int = 3
) -> list[dict[str, str | int]]:
    return [
        {"key": k, "count": v}
        for k, v in sorted(freqs.items(), key=lambda x: -x[1])[:top_n]
    ]


def _estimate_reduction(
    mitigation_name: str,
    freqs: dict[str, Any],
) -> tuple[str, str, float]:
    """Return (expected_risk_reduction, effort, confidence) for a mitigation."""
    sim_count = freqs.get("simulation_count", 0)
    if sim_count == 0:
        return ("No data available", "Medium", 0.0)

    mit_freq = freqs.get("mitigation_frequency", {})
    mit_count = mit_freq.get(mitigation_name, 0)

    # Deterministic estimate based on known containment strategy effects
    reduction_map: dict[str, tuple[str, str]] = {
        "Block Lateral Movement": (
            "Reduces maximum attack depth by 1 hop, limiting propagation.",
            "Low" if mit_count == 0 else ("Medium" if mit_count < 3 else "High"),
        ),
        "Network Segmentation": (
            "Reduces maximum attack depth by 2 hops, containing breaches beyond 3 hops.",
            "Low" if mit_count == 0 else ("Medium" if mit_count < 3 else "High"),
        ),
        "Enable MFA": (
            "Reduces compromised assets by approximately 20% per incident.",
            "Low" if mit_count == 0 else ("Medium" if mit_count < 3 else "High"),
        ),
        "Disable Compromised Endpoint": (
            "Saves at least 1 critical asset per incident.",
            "Low" if mit_count == 0 else ("Medium" if mit_count < 3 else "High"),
        ),
    }
    reduction_desc, effort = reduction_map.get(
        mitigation_name,
        ("Improves overall security posture.", "Medium"),
    )
    confidence = min(0.35 + (mit_count / max(sim_count, 1)) * 0.6, 0.95)
    return reduction_desc, effort, confidence


def _score_item(
    title: str,
    evidence_key: str,
    count: int,
    sim_count: int,
    crit_freq: dict[str, int],
    total_attacks: int,
    mitigation_freq: dict[str, int],
) -> float:
    """Calculate a raw score for a roadmap item."""
    freq_score = count / max(total_attacks, 1)
    crit_score = len(crit_freq) / max(sim_count, 1) if sim_count else 0
    return freq_score * 0.5 + crit_score * 0.3 + min(sim_count / 10, 1) * 0.2


def _build_evidence(
    title: str,
    evidence_key: str,
    count: int,
    sim_count: int,
    mitigation_freq: dict[str, int],
    entry_point_freq: dict[str, int],
    crit_freq: dict[str, int],
) -> str:
    """Build the supporting_evidence string for a roadmap item."""
    evidence_parts = []
    if count > 0:
        evidence_parts.append(f"Observed {count} time(s) across {sim_count} simulation(s).")
    if evidence_key in mitigation_freq:
        evidence_parts.append(f"Mitigation recommended {mitigation_freq[evidence_key]} time(s).")
    if evidence_key in entry_point_freq:
        eps = _freq_summary(entry_point_freq, 2)
        evidence_parts.append(f"Top entry points: {', '.join(e['key'] for e in eps)}.")
    if crit_freq:
        crits = _freq_summary(crit_freq, 2)
        evidence_parts.append(f"Critical assets impacted: {', '.join(e['key'] for e in crits)}.")
    return " ".join(evidence_parts) if evidence_parts else "No data available"


def _create_item(
    title: str,
    evidence_key: str,
    evidence_freq: dict[str, int],
    freqs: dict[str, Any],
) -> dict[str, Any]:
    """Create a complete roadmap item with score and evidence."""
    sim_count = freqs.get("simulation_count", 0)
    asset_attack_freq = freqs.get("asset_attack_frequency", {})
    entry_point_freq = freqs.get("entry_point_frequency", {})
    mitigation_freq = freqs.get("mitigation_frequency", {})
    crit_freq = freqs.get("critical_asset_impact_frequency", {})

    total_attacks = sum(asset_attack_freq.values()) or 1
    count = evidence_freq.get(evidence_key, 0)

    reduction_desc, effort, confidence = _estimate_reduction(title, freqs)
    raw_score = _score_item(title, evidence_key, count, sim_count, crit_freq, total_attacks, mitigation_freq)
    supporting_evidence = _build_evidence(title, evidence_key, count, sim_count, mitigation_freq, entry_point_freq, crit_freq)

    return {
        "title": title,
        "reason": f"Recommended based on {count} occurrence(s) in historical simulations.",
        "expected_risk_reduction": reduction_desc,
        "implementation_effort": effort,
        "confidence": round(confidence, 2),
        "supporting_evidence": supporting_evidence,
        "_score": round(raw_score, 4),
    }


def _build_items(freqs: dict[str, Any]) -> list[dict[str, Any]]:
    """Generate a deterministic set of roadmap items from twin-memory frequencies."""

    sim_count = freqs.get("simulation_count", 0)
    asset_attack_freq = freqs.get("asset_attack_frequency", {})
    entry_point_freq = freqs.get("entry_point_frequency", {})
    attack_path_freq = freqs.get("attack_path_frequency", {})
    mitigation_freq = freqs.get("mitigation_frequency", {})
    crit_freq = freqs.get("critical_asset_impact_frequency", {})

    total_attacks = sum(asset_attack_freq.values()) or 1

    items: list[dict] = []

    # 1. Enable MFA
    items.append(_create_item("Enable Multi-Factor Authentication", "Enable MFA", mitigation_freq, freqs))

    # 2. Block Lateral Movement
    blm = _create_item("Block Lateral Movement", "Block Lateral Movement", mitigation_freq, freqs)
    # Boost score if attack paths are long
    paths = list(attack_path_freq.items())
    if paths:
        avg_depth = sum(len(p.split(" -> ")) * c for p, c in paths) / max(sum(c for _, c in paths), 1)
        blm["_score"] += min(avg_depth / 10, 0.3)
    items.append(blm)

    # 3. Network Segmentation
    ns = _create_item("Network Segmentation", "Network Segmentation", mitigation_freq, freqs)
    # Boost score when attack depth frequently exceeds 3
    if paths and sim_count > 0:
        deep_paths = sum(c for p, c in paths if len(p.split(" -> ")) >= 4)
        if deep_paths > 0:
            ns["_score"] += min(deep_paths / max(sim_count, 1) * 0.5, 0.5)
    items.append(ns)

    # 4. Disable Compromised Endpoint
    dce = _create_item("Disable Compromised Endpoint", "Disable Compromised Endpoint", mitigation_freq, freqs)
    crit_count = sum(crit_freq.values())
    dce["_score"] += min(crit_count / max(total_attacks, 1) * 0.3, 0.3)
    items.append(dce)

    # 5. Harden Entry Points
    top_entry = _freq_summary(entry_point_freq, 1)
    ep_title = f"Harden Entry Point: {top_entry[0]['key']}" if top_entry else "Harden Top Entry Points"
    ep_count = top_entry[0]["count"] if top_entry else 0
    ep_item = _create_item(ep_title, top_entry[0]["key"] if top_entry else "", entry_point_freq, freqs)
    ep_item["_score"] += min(ep_count / max(sim_count, 1) * 0.4, 0.4)
    items.append(ep_item)

    # 6. Protect Critical Assets
    if crit_freq:
        top_crit = _freq_summary(crit_freq, 1)
        ca_title = f"Isolate Critical Asset: {top_crit[0]['key']}" if top_crit else "Isolate Critical Assets"
        ca_count = top_crit[0]["count"] if top_crit else 0
        ca_item = _create_item(ca_title, top_crit[0]["key"] if top_crit else "", crit_freq, freqs)
        ca_item["_score"] += min(ca_count / max(total_attacks, 1) * 0.4, 0.4)
        items.append(ca_item)

    # Sort by score descending, assign priority
    items.sort(key=lambda x: -x["_score"])
    for idx, item in enumerate(items, 1):
        item["priority"] = idx
        del item["_score"]

    return items


def get_roadmap(
    twin_frequencies: dict[str, Any],
    current_evaluation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    freqs = twin_frequencies
    sim_count = freqs.get("simulation_count", 0)

    current_risk = "No data available"
    if current_evaluation:
        current_risk = current_evaluation.get("overall_risk", "No data available")

    if sim_count == 0:
        return {
            "overall_goal": "No data available",
            "current_risk": current_risk,
            "projected_risk": current_risk,
            "roadmap": [],
            "summary": "No data available",
        }

    items = _build_items(freqs)

    # Projected risk: estimate best achievable risk after implementing top items
    current_risk_idx = _RISK_ORDER.get(current_risk, 2)
    depth_reduction = 0
    for item in items[:3]:
        if "Block Lateral Movement" in item["title"]:
            depth_reduction = max(depth_reduction, 1)
        if "Network Segmentation" in item["title"]:
            depth_reduction = max(depth_reduction, 2)
    projected_idx = max(current_risk_idx - (1 if depth_reduction >= 2 else 0), 0)
    projected_risk = _risk_str(projected_idx) if current_risk != "No data available" else current_risk
    if current_risk == "No data available":
        projected_risk = "No data available"
        overall_goal = "No data available"
    else:
        overall_goal = (
            f"Reduce cyber resilience risk from {current_risk} to {projected_risk}"
            if projected_risk != current_risk
            else f"Maintain {current_risk} risk level while improving resilience."
        )

    summary_parts = [
        f"Based on {sim_count} historical simulation(s), the security roadmap recommends {len(items)} improvement(s)."
    ]
    if items:
        summary_parts.append(
            f"Top priority: {items[0]['title']} (confidence: {items[0]['confidence']:.0%})."
        )

    return {
        "overall_goal": overall_goal,
        "current_risk": current_risk,
        "projected_risk": projected_risk,
        "roadmap": [{k: v for k, v in item.items()} for item in items],
        "summary": " ".join(summary_parts),
    }
