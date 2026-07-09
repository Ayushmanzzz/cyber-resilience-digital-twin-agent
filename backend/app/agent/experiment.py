"""Experiment Designer for the Cyber Resilience Digital Twin Agent.

Converts every hypothesis produced by the Hypothesis Engine into a
structured ``Experiment`` that describes *what* to simulate and *why*.
The designer is completely deterministic — no LLM calls, no tools, no
side-effects.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .hypothesis import Hypothesis

logger = logging.getLogger("experiment")


@dataclass
class Experiment:
    """A structured plan for simulating a specific hypothesis.

    Each experiment corresponds to exactly one ``Hypothesis`` and captures
    the objective, simulation type, required assets, and expected outcome
    so downstream tooling can execute the simulation without additional
    reasoning.

    Attributes
    ----------
    id : str
        Unique identifier for the experiment (e.g. ``"E1"``, ``"E2"``).
    hypothesis_id : str
        The ``id`` of the hypothesis this experiment validates.
    objective : str
        A concise statement of what the experiment aims to verify.
    simulation_type : str
        The kind of simulation to run.
    required_assets : list[str]
        Assets that must be included in the simulation.
    expected_outcome : str
        What the simulation is expected to reveal.
    """

    id: str
    hypothesis_id: str
    objective: str
    simulation_type: str
    required_assets: list[str] = field(default_factory=list)
    expected_outcome: str = ""


def _classify_simulation_type(hypothesis: Hypothesis) -> str:
    """Determine the simulation type from the hypothesis statement."""
    stmt_lower = hypothesis.statement.lower()
    if "critical" in stmt_lower and "compromis" in stmt_lower:
        return "critical_asset_simulation"
    if "entry point" in stmt_lower or "entering" in stmt_lower:
        return "attack_path_simulation"
    if "exposed" in stmt_lower or "internet" in stmt_lower:
        return "exposure_simulation"
    if "lateral" in stmt_lower or "trust boundary" in stmt_lower:
        return "lateral_movement_simulation"
    if "control" in stmt_lower or "defense" in stmt_lower:
        return "control_gap_simulation"
    return "attack_path_simulation"


def _build_objective(hypothesis: Hypothesis) -> str:
    """Build a verifiable objective from the hypothesis."""
    stmt = hypothesis.statement.strip().rstrip(".")
    return f"Verify whether {stmt[0].lower()}{stmt[1:]}."


def _build_expected_outcome(hypothesis: Hypothesis, sim_type: str) -> str:
    """Build the expected outcome based on simulation type."""
    mapping = {
        "critical_asset_simulation": (
            "Determine whether critical assets become reachable."
        ),
        "attack_path_simulation": (
            "Determine whether an attacker can reach target assets through the identified path."
        ),
        "exposure_simulation": (
            "Assess the blast radius if the exposed asset is compromised."
        ),
        "lateral_movement_simulation": (
            "Determine whether an attacker can cross the trust boundary."
        ),
        "control_gap_simulation": (
            "Identify which controls would mitigate the identified gap."
        ),
    }
    return mapping.get(sim_type, "Evaluate the impact of the hypothesised attack.")


def design_experiments(hypotheses: list[Hypothesis]) -> list[Experiment]:
    """Convert every *hypothesis* into a structured ``Experiment``.

    This function is fully deterministic — no LLM calls, no randomness,
    and no side-effects.  Each hypothesis produces exactly one experiment.

    Parameters
    ----------
    hypotheses : list[Hypothesis]
        The hypotheses produced by the Hypothesis Engine.

    Returns
    -------
    list[Experiment]
        One experiment per hypothesis.
    """
    experiments: list[Experiment] = []

    for idx, h in enumerate(hypotheses):
        sim_type = _classify_simulation_type(h)
        experiments.append(
            Experiment(
                id=f"E{idx + 1}",
                hypothesis_id=h.id,
                objective=_build_objective(h),
                simulation_type=sim_type,
                required_assets=list(h.affected_assets),
                expected_outcome=_build_expected_outcome(h, sim_type),
            )
        )

    logger.info("Designed %d experiment(s).", len(experiments))
    return experiments
