"""Attack Model Behaviour Registry.

Each supported attack model defines its propagation characteristics,
compromise conditions, and preferred mitigation strategy.  The registry
is a plain dict — no hardcoded if/else chains anywhere.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AttackModelBehaviour:
    """Deterministic behaviour specification for a single attack model.

    Parameters
    ----------
    id : str
        Machine-readable identifier (matches ``AttackModel`` enum values).
    display_name : str
        Human-readable name for UI / reports.
    description : str
        Short explanation of the attack model.
    severity_weight : float
        Multiplier applied to risk scoring (1.0 = baseline).
    preferred_mitigation : str
        Default containment strategy name when data is thin.
    propagation_factor : float
        Fraction of reachable assets the model typically compromises (0-1).
    tags : list[str]
        Arbitrary labels for downstream analytics.
    """

    id: str
    display_name: str
    description: str
    severity_weight: float = 1.0
    preferred_mitigation: str = "Enable MFA"
    propagation_factor: float = 1.0
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "display_name": self.display_name,
            "description": self.description,
            "severity_weight": self.severity_weight,
            "preferred_mitigation": self.preferred_mitigation,
            "propagation_factor": self.propagation_factor,
            "tags": list(self.tags),
        }


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

_registry: dict[str, AttackModelBehaviour] = {}


def register(behaviour: AttackModelBehaviour) -> None:
    _registry[behaviour.id] = behaviour


def get_behaviour(attack_model: str) -> AttackModelBehaviour:
    """Return the behaviour for *attack_model*, falling back to ``generic``."""
    return _registry.get(attack_model, _registry.get("generic", _registry["ransomware"]))


def list_behaviours() -> list[AttackModelBehaviour]:
    return list(_registry.values())


# ---------------------------------------------------------------------------
# Built-in model definitions
# ---------------------------------------------------------------------------

register(AttackModelBehaviour(
    id="ransomware",
    display_name="Ransomware",
    description="Encrypts reachable assets, maximizes propagation, demands payment.",
    severity_weight=1.0,
    preferred_mitigation="Network Segmentation",
    propagation_factor=1.0,
    tags=["encryption", "maximal_propagation", "extortion"],
))

register(AttackModelBehaviour(
    id="credential_theft",
    display_name="Credential Theft",
    description="Steals authentication secrets to impersonate legitimate users.",
    severity_weight=0.9,
    preferred_mitigation="Enable MFA",
    propagation_factor=0.8,
    tags=["authentication", "impersonation", "persistence"],
))

register(AttackModelBehaviour(
    id="insider_threat",
    display_name="Insider Threat",
    description="Abuses authorized access from within the organisation.",
    severity_weight=1.1,
    preferred_mitigation="Disable Compromised Endpoint",
    propagation_factor=0.7,
    tags=["authorized_access", "trust_bypass", "sensitive_data"],
))

register(AttackModelBehaviour(
    id="phishing",
    display_name="Phishing",
    description="Deceives users into revealing credentials or executing malicious code.",
    severity_weight=0.8,
    preferred_mitigation="Enable MFA",
    propagation_factor=0.6,
    tags=["social_engineering", "user_workstation", "credential_harvesting"],
))

register(AttackModelBehaviour(
    id="privilege_escalation",
    display_name="Privilege Escalation",
    description="Elevates from limited access to higher-privileged roles.",
    severity_weight=0.9,
    preferred_mitigation="Disable Compromised Endpoint",
    propagation_factor=0.5,
    tags=["elevation", "admin_access", "exploit"],
))

register(AttackModelBehaviour(
    id="lateral_movement",
    display_name="Lateral Movement",
    description="Moves hop-by-hop across the network to reach high-value targets.",
    severity_weight=0.9,
    preferred_mitigation="Block Lateral Movement",
    propagation_factor=0.75,
    tags=["pivot", "east_west", "multi_hop"],
))

register(AttackModelBehaviour(
    id="malware",
    display_name="Malware",
    description="Installs malicious software to persist, spy, or cause damage.",
    severity_weight=0.9,
    preferred_mitigation="Disable Compromised Endpoint",
    propagation_factor=0.7,
    tags=["persistence", "execution", "payload"],
))

register(AttackModelBehaviour(
    id="sql_injection",
    display_name="SQL Injection",
    description="Injects malicious queries through input fields to exfiltrate or corrupt data.",
    severity_weight=0.85,
    preferred_mitigation="Network Segmentation",
    propagation_factor=0.4,
    tags=["web_application", "database", "data_breach"],
))

register(AttackModelBehaviour(
    id="supply_chain",
    display_name="Supply Chain",
    description="Compromises a trusted third party to breach the primary target.",
    severity_weight=1.1,
    preferred_mitigation="Network Segmentation",
    propagation_factor=0.6,
    tags=["third_party", "vendor", "dependency"],
))

register(AttackModelBehaviour(
    id="generic",
    display_name="Generic Cyber Attack",
    description="A general cyber attack assessment using default parameters.",
    severity_weight=1.0,
    preferred_mitigation="Enable MFA",
    propagation_factor=1.0,
    tags=["generic"],
))
