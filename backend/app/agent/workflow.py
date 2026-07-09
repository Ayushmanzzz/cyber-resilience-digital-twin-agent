"""LangGraph workflow definition.

Builds a StateGraph that sequences the agent stages:
  Observe → Reason → Plan → SelectTool → Execute (×N) → Evaluate → Respond

After every execution the graph checks whether the tool queue still contains
items.  If it does, control loops back to Execute; otherwise it proceeds to
Evaluate.
"""

import logging

from langgraph.graph import END, START, StateGraph

logger = logging.getLogger("workflow")

from .nodes import (
    evaluate_node,
    execute_node,
    observe_node,
    plan_node,
    reason_node,
    respond_node,
    select_tool_node,
)
from .state import AgentState


def _should_continue(state: AgentState) -> str:
    """Return ``"Execute"`` if tools remain, otherwise ``"Evaluate"``."""
    if state.get("tool_queue"):
        return "Execute"
    return "Evaluate"


# ---------------------------------------------------------------------------
# Build graph
# ---------------------------------------------------------------------------

workflow = StateGraph(AgentState)

# Register nodes
workflow.add_node("Observe", observe_node)
workflow.add_node("Reason", reason_node)
workflow.add_node("Plan", plan_node)
workflow.add_node("SelectTool", select_tool_node)
workflow.add_node("Execute", execute_node)
workflow.add_node("Evaluate", evaluate_node)
workflow.add_node("Respond", respond_node)

# Linear pipeline up to the first execute
workflow.add_edge(START, "Observe")
workflow.add_edge("Observe", "Reason")
workflow.add_edge("Reason", "Plan")
workflow.add_edge("Plan", "SelectTool")
workflow.add_edge("SelectTool", "Execute")

# After every execution decide: loop or proceed
workflow.add_conditional_edges(
    "Execute",
    _should_continue,
    {"Execute": "Execute", "Evaluate": "Evaluate"},
)

workflow.add_edge("Evaluate", "Respond")
workflow.add_edge("Respond", END)

# ---------------------------------------------------------------------------
# Compiled runtime
# ---------------------------------------------------------------------------

agent_workflow = workflow.compile()
