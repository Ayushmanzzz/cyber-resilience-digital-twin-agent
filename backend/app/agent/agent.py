"""High-level entry point for the Cyber Resilience Digital Twin Agent.

DigitalTwinAgent wraps the compiled LangGraph workflow and exposes a simple
``run(mission, world_state)`` interface so callers (FastAPI routes, CLI, etc.) never need
to interact with the graph directly.
"""

import logging

from ..analysis.experiment_planner import ExperimentRecommendation
from ..analysis.predictive_risk import PredictiveRiskAnalysis
from ..analysis.root_cause import RootCauseAnalysis
from .experiment_analysis import ExperimentAnalysis
from .state import AgentState
from .twin_context import TwinContext
from .workflow import agent_workflow

logger = logging.getLogger("agent")


class DigitalTwinAgent:
    """Cyber Resilience Digital Twin Agent.

    This class owns the compiled LangGraph and provides the public API
    for executing a mission.  No business logic lives here – everything
    is delegated to the graph nodes defined in ``nodes.py``.
    """

    def __init__(self) -> None:
        self._workflow = agent_workflow

    def run(self, mission: str, world_state: dict | None = None) -> AgentState:
        """Execute one full agent cycle for the given *mission* and *world_state*.

        Parameters
        ----------
        mission : str
            High-level description of what the agent should accomplish.
        world_state : dict | None
            Initial state of the digital-twin environment.  If ``None``
            (the default) an empty dictionary is used.
            The dictionary is not mutated by this method.

        Returns
        -------
        AgentState
            The final state dictionary containing the agent's observations,
            reasoning, plan, tool output, evaluation, and recommendation.
        """
        initial_state: AgentState = {
            "mission": mission,
            "world_state": world_state if world_state is not None else {},
            "observations": [],
            "reasoning": "",
            "current_goal": "",
            "plan": [],
            "tool_queue": [],
            "current_tool": "",
            "execution_result": {},
            "evaluation": "",
            "recommendation": "",
            "confidence": 0.0,
            "twin_context": TwinContext(),
            "questions": [],
            "hypotheses": [],
            "experiments": [],
            "experiment_analysis": ExperimentAnalysis(),
            "attack_model": "generic",
            "root_cause_analysis": RootCauseAnalysis(),
            "predictive_risk": PredictiveRiskAnalysis(),
            "experiment_recommendations": [],
            "twin_intelligence": [],
        }

        final_state = self._workflow.invoke(initial_state)
        return final_state
