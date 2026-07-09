"""Mission Intent Parser.

Classifies a mission string into an attack model using a registry-based
pattern matcher.  The parser is a standalone module — no business logic
from the Goal Engine, Simulation Engine, or Evaluation Engine leaks in.
"""

from __future__ import annotations

import logging
from enum import Enum
from typing import NamedTuple

logger = logging.getLogger("mission_parser")


class AttackModel(str, Enum):
    RANSOMWARE = "ransomware"
    CREDENTIAL_THEFT = "credential_theft"
    INSIDER_THREAT = "insider_threat"
    PHISHING = "phishing"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    LATERAL_MOVEMENT = "lateral_movement"
    MALWARE = "malware"
    SQL_INJECTION = "sql_injection"
    SUPPLY_CHAIN = "supply_chain"
    GENERIC = "generic"


class ModelMatch(NamedTuple):
    attack_model: AttackModel
    confidence: float


# Registry: (keywords, attack_model) ordered by specificity descending
_MODEL_PATTERNS: list[tuple[list[str], AttackModel]] = [
    (["sql injection", "sql_injection", "sql", "database query", "inject"], AttackModel.SQL_INJECTION),
    (["supply chain", "supply_chain", "third party", "vendor", "dependency chain"], AttackModel.SUPPLY_CHAIN),
    (["credential theft", "credential_theft", "stolen credential", "password theft", "authentication bypass", "credential"], AttackModel.CREDENTIAL_THEFT),
    (["privilege escalation", "privilege_escalation", "escalation", "elevation", "root", "superuser", "sudo", "admin access"], AttackModel.PRIVILEGE_ESCALATION),
    (["lateral movement", "lateral_movement", "east west", "pivot", "hop", "lateral"], AttackModel.LATERAL_MOVEMENT),
    (["insider threat", "insider_threat", "insider", "authorized user", "internal user", "disgruntled", "privileged insider"], AttackModel.INSIDER_THREAT),
    (["phishing", "phish", "spear phishing", "spearphishing", "malicious email", "social engineering", "email based"], AttackModel.PHISHING),
    (["malware", "virus", "trojan", "worm", "backdoor", "malicious software", "malicious program"], AttackModel.MALWARE),
    (["ransomware", "ransom", "encrypt", "crypto", "ransomware resilience"], AttackModel.RANSOMWARE),
]


def classify_mission(mission: str) -> ModelMatch:
    """Return the most specific AttackModel for *mission*.

    Uses case-insensitive substring matching against a priority-ordered
    registry.  Returns ``(GENERIC, 0.0)`` when no model matches.
    """
    ml = mission.lower()

    best_match: AttackModel = AttackModel.GENERIC
    best_score = 0.0

    for keywords, model in _MODEL_PATTERNS:
        matches = sum(1 for kw in keywords if kw in ml)
        if matches > 0:
            score = matches / len(keywords)
            if score > best_score:
                best_score = score
                best_match = model

    if best_match != AttackModel.GENERIC:
        logger.debug("Classified mission as %s (score=%.2f)", best_match.value, best_score)
    else:
        logger.debug("No model matched — defaulting to generic")

    return ModelMatch(attack_model=best_match, confidence=best_score)
