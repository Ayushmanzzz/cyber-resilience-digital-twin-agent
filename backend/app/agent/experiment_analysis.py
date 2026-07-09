"""Experiment Analysis Engine for the Cyber Resilience Digital Twin Agent.

Analyzes simulation experiment results and produces a deterministic
comparative summary.  No LLM calls, no randomness, no side-effects.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("experiment_analysis")


@dataclass
class ExperimentAnalysis:
    """A comparative summary of all executed simulation experiments.

    Attributes
    ----------
    total_experiments : int
        The total number of experiments executed.
    successful_experiments : int
        Number of experiments that produced at least one attack path.
    failed_experiments : int
        Number of experiments that produced no attack paths.
    highest_impact_experiment : str
        The ``experiment_id`` of the experiment that affected the most assets.
    highest_impact_assets : list[str]
        Assets affected by the highest-impact experiment.
    summary : str
        A deterministic human-readable summary of the experiment results.
    """

    total_experiments: int = 0
    successful_experiments: int = 0
    failed_experiments: int = 0
    highest_impact_experiment: str = ""
    highest_impact_assets: list[str] = field(default_factory=list)
    summary: str = ""


def analyze_experiments(
    experiment_results: list[dict[str, Any]],
) -> ExperimentAnalysis:
    """Analyze *experiment_results* and produce a comparative summary.

    Parameters
    ----------
    experiment_results : list[dict]
        The per-experiment results stored under
        ``world_state["simulation"]["experiment_results"]``.

    Returns
    -------
    ExperimentAnalysis
        A populated comparative analysis.
    """
    total = len(experiment_results)
    if total == 0:
        return ExperimentAnalysis(
            summary="No experiments were executed."
        )

    successful = sum(1 for r in experiment_results if r.get("success") is True)
    failed = total - successful

    # Highest impact = experiment affecting the largest number of assets
    best: dict[str, Any] | None = None
    best_count = -1
    for r in experiment_results:
        assets = r.get("affected_assets", [])
        if len(assets) > best_count:
            best = r
            best_count = len(assets)

    highest_id = best.get("experiment_id", "") if best else ""
    highest_assets = list(best.get("affected_assets", [])) if best else []

    summary = (
        f"Executed {total} experiment(s): {successful} successful, "
        f"{failed} failed. "
        f"Highest-impact experiment: {highest_id or 'N/A'} "
        f"({best_count if best else 0} asset(s) affected)."
    )

    logger.info("Analyzed %d experiment(s).", total)

    return ExperimentAnalysis(
        total_experiments=total,
        successful_experiments=successful,
        failed_experiments=failed,
        highest_impact_experiment=highest_id,
        highest_impact_assets=highest_assets,
        summary=summary,
    )
