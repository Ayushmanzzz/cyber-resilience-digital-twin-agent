"""Abstract base for all agent tools.

Every concrete tool (e.g. network scanner, config parser) must inherit from
Tool and implement ``name`` and ``execute``.  This lets the ToolRouter treat
all tools polymorphically.
"""

from abc import ABC, abstractmethod
from typing import Any

from ..agent.state import AgentState


def tool_result(
    status: str,
    tool_name: str,
    summary: str,
    errors: list[str] | None = None,
) -> dict[str, Any]:
    """Build a standardised execution-metadata dict.

    Parameters
    ----------
    status : {"success", "error"}
    tool_name : str
    summary : str
    errors : list[str], optional
    """
    return {
        "status": status,
        "tool_name": tool_name,
        "summary": summary,
        "errors": errors or [],
    }


class Tool(ABC):
    """Interface that every agent tool must satisfy."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier used by the router to look up this tool."""

    @abstractmethod
    def execute(self, state: AgentState) -> dict:
        """Run the tool against the current agent state.

        Parameters
        ----------
        state : AgentState
            Snapshot of the agent's world before execution.

        Returns
        -------
        dict
            Execution metadata with keys ``status``, ``tool_name``,
            ``summary``, and ``errors``.
        """
