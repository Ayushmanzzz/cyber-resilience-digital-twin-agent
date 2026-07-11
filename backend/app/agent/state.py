from typing import TypedDict

from ..analysis.experiment_planner import ExperimentRecommendation
from ..analysis.predictive_risk import PredictiveRiskAnalysis
from ..analysis.root_cause import RootCauseAnalysis
from ..analysis.twin_intelligence import TwinInsight
from .curiosity import Question
from .experiment import Experiment
from .experiment_analysis import ExperimentAnalysis
from .hypothesis import Hypothesis
from .twin_context import TwinContext


class AgentState(TypedDict):
    """Holds all context passed between nodes in the agent graph.

    Each node reads from and writes to this dictionary, giving LangGraph
    a single shared state object that drives the entire reasoning loop.
    """

    mission: str
    world_state: dict
    observations: list[str]
    reasoning: str
    current_goal: str
    plan: list[str]
    tool_queue: list[str]
    current_tool: str
    execution_result: dict
    evaluation: str
    recommendation: str
    confidence: float
    twin_context: TwinContext
    questions: list[Question]
    hypotheses: list[Hypothesis]
    attack_model: str
    experiments: list[Experiment]
    experiment_analysis: ExperimentAnalysis
    root_cause_analysis: RootCauseAnalysis
    predictive_risk: PredictiveRiskAnalysis
    experiment_recommendations: list[ExperimentRecommendation]
    twin_intelligence: list[TwinInsight]
