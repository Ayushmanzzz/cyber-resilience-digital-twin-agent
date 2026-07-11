"""Agent node functions.

Each node is a callable that accepts the current AgentState and returns an
updated AgentState.  Nodes are wired together inside workflow.py to form a
LangGraph StateGraph.
"""

import logging

from ..analysis.experiment_planner import ExperimentPlanner
from ..analysis.predictive_risk import PredictiveRiskAnalysis, PredictiveRiskEngine
from ..analysis.root_cause import RootCauseAnalysis, RootCauseAnalyzer
from ..analysis.twin_intelligence import TwinIntelligenceEngine
from ..tools.router import tool_router
from .curiosity import generate_questions
from .experiment import design_experiments
from .experiment_analysis import ExperimentAnalysis, analyze_experiments
from .hypothesis import generate_hypotheses
from .llm import ReasoningEngine
from .mission_parser import classify_mission
from .state import AgentState
from .twin_context import build_twin_context

logger = logging.getLogger("agent")

# Every resilience assessment runs the SAME full pipeline regardless of
# mission type.  The attack model (set by the Mission Intent Parser)
# is the only thing that changes between missions.
_FULL_PIPELINE = [
    "build_twin",
    "plan_attack",
    "simulate_attack",
    "analyze_containment",
    "evaluate_resilience",
]


def reason_node(state: AgentState) -> AgentState:
    """Analyse the mission via the ReasoningEngine and store reasoning + goal.

    Before invoking the LLM a ``TwinContext`` is built from the current
    world state to capture a structured semantic summary of the environment.

    The Mission Intent Parser also runs here to classify the mission into
    an attack model — this is the only mission-specific parameter that
    downstream tools consume.
    """
    logger.debug("node entered: Reason")
    state["twin_context"] = build_twin_context(state["world_state"])
    state["questions"] = generate_questions(state["twin_context"])
    state["hypotheses"] = generate_hypotheses(state["questions"], state["twin_context"])
    state["experiments"] = design_experiments(state["hypotheses"])

    # Classify mission into an attack model
    model_match = classify_mission(state["mission"])
    state["attack_model"] = model_match.attack_model.value
    logger.debug("Attack model: %s (confidence=%.2f)", state["attack_model"], model_match.confidence)

    engine = ReasoningEngine()
    result = engine.reason(state["mission"])
    state["reasoning"] = result["reasoning"]
    state["current_goal"] = result["current_goal"]
    logger.debug("node exited: Reason")
    return state


def plan_node(state: AgentState) -> AgentState:
    """Translate the current goal into a human-readable plan (no tool names)."""
    logger.debug("node entered: Plan")
    attack_model = state.get("attack_model", "generic")
    state["plan"] = [
        f"Classify mission as {attack_model} assessment",
        "Build the digital twin",
        "Discover attack paths",
        "Simulate attack progression",
        "Evaluate containment strategies",
        "Evaluate cyber resilience",
    ]
    logger.debug("node exited: Plan")
    return state


def select_tool_node(state: AgentState) -> AgentState:
    """Map the current goal to an ordered queue of tool names.

    The LLM never sees tool names – this node acts as the sole bridge
    between the reasoning layer and the tool layer.
    """
    logger.debug("node entered: SelectTool")
    state["tool_queue"] = list(_FULL_PIPELINE)
    logger.debug("node exited: SelectTool")
    return state


def execute_node(state: AgentState) -> AgentState:
    """Pop the next tool from the queue and execute it.

    If execution fails (status == "error") the tool queue is cleared
    immediately so no further tools are attempted.
    """
    logger.debug("node entered: Execute")
    queue = state.get("tool_queue", [])

    if not queue:
        state["execution_result"] = {}
        logger.debug("node exited: Execute")
        return state

    tool_name = queue.pop(0)
    state["current_tool"] = tool_name

    try:
        result = tool_router.execute(tool_name, state)
    except Exception as exc:
        result = {
            "status": "error",
            "tool_name": tool_name,
            "summary": "Tool execution failed.",
            "errors": [str(exc)],
        }
    state["execution_result"] = result

    if result.get("status") == "error":
        state["tool_queue"] = []
        state["evaluation"] = "Execution halted due to tool failure."

    logger.debug("node exited: Execute")
    return state


def evaluate_node(state: AgentState) -> AgentState:
    """Assess execution results.

    If the last tool failed, skip evaluation and preserve the failure
    message already set by execute_node.
    """
    logger.debug("node entered: Evaluate")
    result = state.get("execution_result", {})
    if result.get("status") == "error":
        logger.debug("node exited: Evaluate")
        return state

    ev = state.get("world_state", {}).get("evaluation")
    if ev is not None:
        state["evaluation"] = ev.get("overall_risk", "")
        state["confidence"] = ev.get("confidence", 0.0)

        best = ev.get("best_strategy")
        if best:
            state["recommendation"] = (
                f"Recommended strategy: {best.get('name', 'N/A')} "
                f"(estimated assets saved: {best.get('estimated_assets_saved', 'N/A')})"
            )
        else:
            state["recommendation"] = "No containment strategy recommended."

    # Analyze experiment results after simulation completes
    sim = state.get("world_state", {}).get("simulation", {})
    experiment_results = sim.get("experiment_results", [])
    state["experiment_analysis"] = analyze_experiments(experiment_results)

    logger.debug("node exited: Evaluate")
    return state


def root_cause_node(state: AgentState) -> AgentState:
    """Analyse why the attack succeeded using deterministic root cause analysis.

    Runs after Evaluate (experiment analysis) and before Respond.
    Produces a structured ``RootCauseAnalysis`` stored in
    ``state["root_cause_analysis"]``.
    """
    logger.debug("node entered: RootCause")
    ws = state.get("world_state", {})
    sim = ws.get("simulation") or {}
    containment = ws.get("containment_analysis") or {}
    attack_model = state.get("attack_model", "generic")

    analyzer = RootCauseAnalyzer()
    state["root_cause_analysis"] = analyzer.analyze(
        world_state=ws,
        simulation=sim,
        containment_analysis=containment,
        attack_model=attack_model,
    )
    logger.debug("node exited: RootCause")
    return state


def predictive_risk_node(state: AgentState) -> AgentState:
    """Predict future cyber risk using deterministic scoring.

    Runs after RootCause and before Respond.  Uses world state, simulation
    data, twin memory frequencies, and root cause analysis to produce a
    ``PredictiveRiskAnalysis`` stored in ``state["predictive_risk"]``.
    """
    logger.debug("node entered: PredictiveRisk")
    ws = state.get("world_state", {})
    sim = ws.get("simulation") or {}
    root_cause = state.get("root_cause_analysis")

    # Import twin_memory here to avoid circular imports
    from ..memory.twin_memory import twin_memory

    twin_memory_data = twin_memory.get_raw_frequencies()

    root_cause_dict = None
    if root_cause:
        from dataclasses import asdict
        root_cause_dict = asdict(root_cause)

    engine = PredictiveRiskEngine()
    state["predictive_risk"] = engine.predict(
        world_state=ws,
        simulation=sim,
        twin_memory_data=twin_memory_data,
        root_cause_analysis=root_cause_dict,
    )
    logger.debug("node exited: PredictiveRisk")
    return state


def experiment_planner_node(state: AgentState) -> AgentState:
    """Recommend the next experiments using deterministic planning.

    Runs after PredictiveRisk and before Respond.  Uses twin memory,
    predictive risk analysis, root cause analysis, and world state to
    produce a list of ``ExperimentRecommendation`` objects stored in
    ``state["experiment_recommendations"]``.
    """
    logger.debug("node entered: ExperimentPlanner")
    ws = state.get("world_state", {})
    predictive_risk = state.get("predictive_risk")
    root_cause = state.get("root_cause_analysis")

    from ..memory.twin_memory import twin_memory

    twin_memory_data = twin_memory.get_raw_frequencies()

    predictive_risk_dict = None
    if predictive_risk:
        from dataclasses import asdict
        predictive_risk_dict = asdict(predictive_risk)

    root_cause_dict = None
    if root_cause:
        from dataclasses import asdict
        root_cause_dict = asdict(root_cause)

    planner = ExperimentPlanner()
    state["experiment_recommendations"] = planner.plan(
        twin_memory_data=twin_memory_data,
        predictive_risk=predictive_risk_dict,
        root_cause_analysis=root_cause_dict,
        world_state=ws,
    )
    logger.debug("node exited: ExperimentPlanner")
    return state


def twin_intelligence_node(state: AgentState) -> AgentState:
    """Discover patterns from historical knowledge in Twin Memory.

    Runs after ExperimentPlanner and before Respond.  Uses twin memory
    frequencies, predictive risk, root cause analysis, and experiment
    recommendations to produce a list of ``TwinInsight`` objects stored
    in ``state["twin_intelligence"]``.
    """
    logger.debug("node entered: TwinIntelligence")
    predictive_risk = state.get("predictive_risk")
    root_cause = state.get("root_cause_analysis")
    experiment_recs = state.get("experiment_recommendations")

    from ..memory.twin_memory import twin_memory

    twin_memory_data = twin_memory.get_raw_frequencies()

    predictive_risk_dict = None
    if predictive_risk:
        from dataclasses import asdict
        predictive_risk_dict = asdict(predictive_risk)

    root_cause_dict = None
    if root_cause:
        from dataclasses import asdict
        root_cause_dict = asdict(root_cause)

    experiment_recs_dicts = None
    if experiment_recs:
        from dataclasses import asdict
        experiment_recs_dicts = [asdict(r) for r in experiment_recs]

    engine = TwinIntelligenceEngine()
    state["twin_intelligence"] = engine.generate(
        twin_memory_data=twin_memory_data,
        predictive_risk=predictive_risk_dict,
        root_cause_analysis=root_cause_dict,
        experiment_recommendations=experiment_recs_dicts,
    )
    logger.debug("node exited: TwinIntelligence")
    return state


def _format_value(v: object) -> str:
    if v is None:
        return "No data available"
    if isinstance(v, float):
        return f"{v:.2f}"
    return str(v)


def respond_node(state: AgentState) -> AgentState:
    """Produce the final recommendation.

    On failure, returns a structured error response.
    Otherwise builds a report from data stored in world_state.
    """
    logger.debug("node entered: Respond")
    exec_result = state.get("execution_result", {})

    if exec_result.get("status") == "error":
        state["recommendation"] = "Unable to complete mission."
        state["reasoning"] = (
            f"Reason: {exec_result.get('summary', 'Unknown error')}.\n"
            f"Errors: {exec_result.get('errors', [])}"
        )
        state["confidence"] = 0.0
        logger.debug("node exited: Respond")
        return state

    ws = state.get("world_state", {})
    ev = ws.get("evaluation", {})

    overall_risk = _format_value(ev.get("overall_risk"))
    best_strategy_data = ev.get("best_strategy")
    if best_strategy_data:
        best_strategy = _format_value(best_strategy_data.get("name"))
    else:
        best_strategy = "No data available"
    confidence = _format_value(ev.get("confidence"))

    sim = ws.get("simulation", {})
    timelines = sim.get("timelines", [])
    total_impacted = _format_value(sim.get("total_assets_impacted"))
    max_depth = _format_value(sim.get("maximum_attack_depth"))

    if timelines:
        mission_status = "Completed"
        summary = (
            f"Simulated {len(timelines)} attack path(s) impacting "
            f"{total_impacted} assets (max depth {max_depth})."
        )
    else:
        mission_status = "Completed (no attack data)"
        summary = "No attack paths were found or simulated."

    report = (
        f"Overall Risk: {overall_risk}\n"
        f"Best Strategy: {best_strategy}\n"
        f"Confidence: {confidence}\n"
        f"Mission Status: {mission_status}\n"
        f"Summary: {summary}"
    )
    state["recommendation"] = report

    logger.debug("node exited: Respond")
    return state
