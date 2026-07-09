"""Deterministic natural-language scenario parser.

Extracts structured ``Scenario`` fields from a free-text attack description
using regex and string matching.  No LLM calls.

If information cannot be extracted the corresponding field is left empty.
"""

from __future__ import annotations

import re
from typing import Any


def parse_scenario_description(text: str) -> dict[str, Any]:
    """Parse a natural-language attack description into structured fields.

    Returns a dict with keys ``name``, ``entry_point``, ``goal``, ``steps``.
    Unavailable fields are returned as empty string / empty list.
    """
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return {"name": "", "entry_point": "", "goal": "", "steps": []}

    entry_point = _extract_entry_point(text)
    goal = _extract_goal(text)
    steps = _extract_steps(text)
    name = text if len(text) <= 60 else text[:57] + "..."

    return {
        "name": name,
        "entry_point": entry_point,
        "goal": goal,
        "steps": steps,
    }


def _extract_entry_point(text: str) -> str:
    """Return the first asset-like name following a compromise verb."""
    patterns = [
        (
            r"(?:compromises?|breaches?|enters?|infects?|hacks?|"
            r"gains?\s+access\s+(?:to|through|via))\s+"
            r"([A-Z][A-Za-z0-9_-]*(?:\s+[A-Z][A-Za-z0-9_-]*)*)"
        ),
        r"(?:through|via)\s+([A-Z][A-Za-z0-9_-]*)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            val = match.group(1).rstrip(".,;:")
            if val:
                return val
    return ""


def _extract_goal(text: str) -> str:
    """Return the final objective clause from the description.

    Prefers the last ``to <infinitive>`` or ``and <action>`` clause so
    that a directional ``to`` (e.g. "moves laterally to Server") is
    not mistaken for the goal.
    """
    # Last "and <action>" clause (most common goal pattern)
    matches = list(re.finditer(r"and\s+(?:finally\s+)?(.+?)(?:\.|,|$)", text))
    if matches:
        val = matches[-1].group(1).strip().rstrip(".,;:")
        if val:
            return val

    # Last "to <infinitive>" clause
    matches = list(re.finditer(r"to\s+(.+?)(?:\.|,|$)", text))
    if matches:
        val = matches[-1].group(1).strip().rstrip(".,;:")
        if val:
            return val

    return ""


def _extract_steps(text: str) -> list[str]:
    """Split the description into individual attack-step phrases."""
    normalized = re.sub(r"\s+and\s+then\s+", "\n", text)
    normalized = re.sub(r"\s+then\s+", "\n", normalized)
    normalized = re.sub(r"\s+followed\s+by\s+", "\n", normalized)
    normalized = re.sub(r"\s+and\s+", "\n", normalized)
    normalized = re.sub(r"\s*,\s*", "\n", normalized)

    segments = [
        s.strip().rstrip(".,;:")
        for s in normalized.split("\n")
        if s.strip()
    ]

    steps: list[str] = []
    for seg in segments:
        seg = re.sub(
            r"^(?:The\s+)?"
            r"(?:attacker|adversary|threat\s+actor|hacker)\s+",
            "",
            seg,
            flags=re.IGNORECASE,
        ).strip()
        if seg:
            seg = seg[0].upper() + seg[1:]
            steps.append(seg)
    return steps
