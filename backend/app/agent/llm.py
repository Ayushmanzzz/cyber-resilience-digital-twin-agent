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
    "assess_resilience",
    "assess_ransomware_resilience",
    "simulate_attack",
    "analyze_containment",
    "evaluate_resilience",
})

_GOAL_ALIASES: dict[str, str] = {
    # Digital twin
    "build_digital_twin": "assess_resilience",
    "build a digital twin": "assess_resilience",
    "build digital twin": "assess_resilience",
    "construct digital twin": "assess_resilience",
    # Attack paths
    "find_attack_paths": "assess_resilience",
    "find attack paths": "assess_resilience",
    "find attack path": "assess_resilience",
    "discover attack paths": "assess_resilience",
    # Universal assessment
    "assess_resilience": "assess_resilience",
    "assess resilience": "assess_resilience",
    "cyber resilience assessment": "assess_resilience",
    "resilience assessment": "assess_resilience",
    "perform assessment": "assess_resilience",
    # Backward-compat alias
    "assess_ransomware_resilience": "assess_resilience",
    "assess ransomware resilience": "assess_resilience",
    "ransomware assessment": "assess_resilience",
    # Simulation / containment / evaluation
    "simulate_attack": "assess_resilience",
    "simulate attack": "assess_resilience",
    "attack simulation": "assess_resilience",
    "analyze_containment": "assess_resilience",
    "analyze containment": "assess_resilience",
    "containment analysis": "assess_resilience",
    "evaluate_resilience": "assess_resilience",
    "evaluate resilience": "assess_resilience",
    "resilience evaluation": "assess_resilience",
}


def _normalise_goal(raw: str, mission: str = "") -> str:
    """Map a raw goal string to the universal ``assess_resilience`` goal.

    Every assessment mission executes the same pipeline — only the
    attack model (set by the Mission Intent Parser) changes.
    """
    key = raw.strip().lower()
    key = re.sub(r"[^a-z0-9_ ]", "", key)
    key = re.sub(r"\s+", " ", key)

    canonical = _GOAL_ALIASES.get(key)
    if canonical is not None:
        return canonical

    logger.warning("Unknown goal %r – defaulting to assess_resilience", raw)
    return "assess_resilience"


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
    '    - "assess_resilience"    (for any cyber resilience assessment)\n'
    '    - "build_digital_twin"   (when the mission requires constructing a network model)\n'
    '    - "find_attack_paths"    (when the mission asks to discover attack vectors)\n'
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
