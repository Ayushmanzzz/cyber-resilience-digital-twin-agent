"""Deterministic Curiosity Engine for the Cyber Resilience Digital Twin Agent.

The Curiosity Engine generates intelligent cybersecurity questions based
on the current ``TwinContext``.  It never calls an LLM, never uses
randomness, and never modifies any state — it is purely analytical.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from .twin_context import TwinContext

logger = logging.getLogger("curiosity")


@dataclass
class Question:
    """A single cybersecurity research question derived from the digital twin.

    Each question is generated deterministically based on the semantic
    content of ``TwinContext`` and carries a human-readable rationale so
    downstream components (or human operators) can understand *why* it
    was asked.

    Attributes
    ----------
    id : str
        Unique identifier for the question (e.g. ``"Q1"``, ``"Q2"``).
    category : str
        Semantic category of the question.
    priority : str
        Urgency level — ``"HIGH"`` or ``"MEDIUM"``.
    text : str
        The question itself, expressed in plain English.
    reason : str
        Explanation of why this question matters for the mission.
    related_assets : list[str]
        Names or identifiers of the assets this question concerns.
    """

    id: str
    category: str
    priority: str
    text: str
    reason: str
    related_assets: list[str] = field(default_factory=list)


def _asset_ids(assets: list[dict[str, Any]]) -> list[str]:
    """Extract ``id`` values from a list of asset dictionaries."""
    return [str(a["id"]) for a in assets if a.get("id")]


def generate_questions(twin_context: TwinContext) -> list[Question]:
    """Generate a deterministic list of research questions from *twin_context*.

    Each rule inspects a specific aspect of the twin context and produces
    zero or one questions.  Rules are evaluated in a fixed order and every
    generated question carries a unique ``id``, a ``category``, a
    ``priority``, the question ``text``, a human-readable ``reason``, and
    a list of ``related_assets``.

    Parameters
    ----------
    twin_context : TwinContext
        The semantic context produced by ``build_twin_context``.

    Returns
    -------
    list[Question]
        A (possibly empty) list of generated questions.
    """
    questions: list[Question] = []

    # ------------------------------------------------------------------
    # Helper to build a question and append it
    # ------------------------------------------------------------------
    def _add(
        category: str,
        priority: str,
        text: str,
        reason: str,
        related_assets: list[str],
    ) -> None:
        qid = f"Q{len(questions) + 1}"
        questions.append(
            Question(
                id=qid,
                category=category,
                priority=priority,
                text=text,
                reason=reason,
                related_assets=related_assets,
            )
        )

    # ------------------------------------------------------------------
    # Rule 1 — Critical assets exist
    # ------------------------------------------------------------------
    if twin_context.critical_assets:
        asset_ids = [str(a.get("id", "?")) for a in twin_context.critical_assets]
        _add(
            category="critical_asset_protection",
            priority="HIGH",
            text="Can the critical asset be compromised?",
            reason="Critical assets have the highest business impact.",
            related_assets=asset_ids,
        )

    # ------------------------------------------------------------------
    # Rule 2 — Entry points exist
    # ------------------------------------------------------------------
    if twin_context.entry_points:
        _add(
            category="attack_path_analysis",
            priority="HIGH",
            text="Can an attacker entering through this entry point reach critical assets?",
            reason="Entry points represent the initial attack surface.",
            related_assets=list(twin_context.entry_points),
        )

    # ------------------------------------------------------------------
    # Rule 3 — Internet-facing assets exist
    # ------------------------------------------------------------------
    if twin_context.internet_facing_assets:
        _add(
            category="exposure_analysis",
            priority="MEDIUM",
            text="What happens if this exposed asset is compromised?",
            reason="Internet-facing assets are directly reachable by attackers.",
            related_assets=list(twin_context.internet_facing_assets),
        )

    # ------------------------------------------------------------------
    # Rule 4 — Trust boundaries exist
    # ------------------------------------------------------------------
    if twin_context.trust_boundaries:
        tb_names: list[str] = []
        for tb in twin_context.trust_boundaries:
            name = tb.get("name") or tb.get("id")
            if name:
                tb_names.append(str(name))
        _add(
            category="lateral_movement",
            priority="MEDIUM",
            text="Can an attacker laterally move across this trust boundary?",
            reason="Trust boundaries separate security zones; crossing them escalates risk.",
            related_assets=tb_names,
        )

    # ------------------------------------------------------------------
    # Rule 5 — No security controls
    # ------------------------------------------------------------------
    if not twin_context.security_controls:
        _add(
            category="security_gap",
            priority="HIGH",
            text="Which security controls should be introduced first?",
            reason="No security controls are currently defined, leaving the environment vulnerable.",
            related_assets=[],
        )

    logger.info("Generated %d research question(s).", len(questions))
    return questions
