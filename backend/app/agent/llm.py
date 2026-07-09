"""LLM-powered reasoning engine.

Wraps a LangChain ChatOllama instance configured with DeepSeek-R1.
The engine is used exclusively by the Reason node to analyse the agent's
mission and produce a structured reasoning trace with a clear next goal.
"""

import json
import logging
import re

from langchain_ollama import ChatOllama

from app.config import settings

logger = logging.getLogger("llm")

_ALLOWED_GOALS = frozenset({
    "build_digital_twin",
    "find_attack_paths",
    "assess_ransomware_resilience",
    "simulate_attack",
    "analyze_containment",
    "evaluate_resilience",
})

_GOAL_ALIASES: dict[str, str] = {
    "build_digital_twin": "build_digital_twin",
    "build a digital twin": "build_digital_twin",
    "build digital twin": "build_digital_twin",
    "construct digital twin": "build_digital_twin",
    "find_attack_paths": "find_attack_paths",
    "find attack paths": "find_attack_paths",
    "find attack path": "find_attack_paths",
    "discover attack paths": "find_attack_paths",
    "assess_ransomware_resilience": "assess_ransomware_resilience",
    "assess ransomware resilience": "assess_ransomware_resilience",
    "ransomware assessment": "assess_ransomware_resilience",
    "simulate_attack": "simulate_attack",
    "simulate attack": "simulate_attack",
    "attack simulation": "simulate_attack",
    "analyze_containment": "analyze_containment",
    "analyze containment": "analyze_containment",
    "containment analysis": "analyze_containment",
    "evaluate_resilience": "evaluate_resilience",
    "evaluate resilience": "evaluate_resilience",
    "resilience evaluation": "evaluate_resilience",
}


_MISSION_GOAL_OVERRIDES: list[tuple[str, str]] = [
    ("ransomware", "assess_ransomware_resilience"),
    ("ransomware resilience", "assess_ransomware_resilience"),
]


def _normalise_goal(raw: str, mission: str = "") -> str:
    """Map a raw goal string to one of the allowed canonical goals.

    Uses lowercase normalisation and a deterministic alias dictionary.
    If no mapping is found the mission is checked for known keywords.
    Otherwise defaults to ``assess_ransomware_resilience`` and a warning
    is logged.
    """
    # Mission-level override – when the mission clearly describes a
    # known scenario, use the matching canonical goal regardless of
    # what the model returned.
    ml = mission.lower()
    for keyword, goal in _MISSION_GOAL_OVERRIDES:
        if keyword in ml:
            return goal

    key = raw.strip().lower()
    key = re.sub(r"[^a-z0-9_ ]", "", key)
    key = re.sub(r"\s+", " ", key)

    canonical = _GOAL_ALIASES.get(key)
    if canonical is not None:
        return canonical

    logger.warning("Unknown goal %r – defaulting to assess_ransomware_resilience", raw)
    return "assess_ransomware_resilience"


_SYSTEM_PROMPT = (
    "You are an expert cybersecurity architect.\n\n"
    "Your job is NOT to answer the user's question.\n\n"
    "Your job is to determine what information is required before solving the problem.\n\n"
    "Return ONLY valid JSON.\n\n"
    "Do not explain your reasoning.\n\n"
    "Do not include <think> blocks.\n\n"
    "Do not include markdown.\n\n"
    "Return only the JSON object.\n\n"
    "Return a JSON object with exactly two keys:\n"
    '  "required_information": list of strings describing what data is needed\n'
    '  "next_goal": the single BEST goal for the mission selected from this list:\n'
    '    - "build_digital_twin"   (when the mission requires constructing a network model)\n'
    '    - "find_attack_paths"    (when the mission asks to discover attack vectors)\n'
    '    - "assess_ransomware_resilience"  (when the mission is about ransomware readiness)\n'
    '    - "simulate_attack"      (when the mission asks to run a simulation)\n'
    '    - "analyze_containment"  (when the mission asks to evaluate defenses)\n'
    '    - "evaluate_resilience"  (when the mission asks for a final assessment)\n\n'
    "Never invent attack paths.\n\n"
    "Never recommend defenses.\n\n"
    "Never simulate attacks."
)


class ReasoningEngine:
    """Thin wrapper around ChatOllama for structured reasoning."""

    def __init__(self) -> None:
        self._llm = ChatOllama(
            model=settings.OLLAMA_MODEL,
            temperature=0,
            base_url=settings.OLLAMA_BASE_URL,
            client_kwargs={"timeout": 60},
        )

    def reason(self, mission: str) -> dict:
        """Analyse the mission and return structured reasoning.

        Returns
        -------
        dict
            Keys:
                reasoning          – human-readable reasoning trace (str)
                current_goal       – the next goal extracted from the LLM output (str)

        Raises
        ------
        ValueError
            If the model response is not valid JSON.
        """
        logger.debug("Calling DeepSeek...")
        response = self._llm.invoke(
            [
                ("system", _SYSTEM_PROMPT),
                ("human", f"Mission: {mission}"),
            ]
        )
        logger.debug("DeepSeek returned.")
        raw = str(response.content)

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            logger.error("Invalid JSON from model. Raw response:\n%s", raw)
            raise ValueError(
                f"Model returned invalid JSON. Response:\n{raw}"
            ) from None

        next_goal = _normalise_goal(parsed.get("next_goal", ""), mission)
        logger.debug("Parsed next_goal: %s", next_goal)

        return {
            "reasoning": json.dumps(parsed, indent=2),
            "current_goal": next_goal,
        }
