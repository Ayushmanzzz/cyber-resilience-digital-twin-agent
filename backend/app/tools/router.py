"""Central registry for agent tools.

The ToolRouter lets nodes discover and invoke tools by name without
hard-coding imports.  Tools are registered at startup and called via
``execute(name, state)``.
"""

import logging

from ..agent.state import AgentState
from .base import Tool

logger = logging.getLogger("tools")


class ToolNotFoundError(LookupError):
    """Raised when ``get`` or ``execute`` is called for an unregistered tool."""


class ToolRouter:
    """Maps tool names → Tool instances and dispatches execution."""

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """Register a *tool* so it can be looked up by ``tool.name``."""
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        """Return the registered tool identified by *name*.

        Raises
        ------
        ToolNotFoundError
            If no tool with that name has been registered.
        """
        try:
            return self._tools[name]
        except KeyError:
            raise ToolNotFoundError(
                f"Tool '{name}' is not registered. "
                f"Available tools: {list(self._tools)}"
            ) from None

    def execute(self, name: str, state: AgentState) -> dict:
        """Look up the tool *name* and invoke it with *state*.

        Shortcut for ``router.get(name).execute(state)``.
        """
        return self.get(name).execute(state)


# Singleton instance populated at import time.
tool_router = ToolRouter()

# ---------------------------------------------------------------------------
# Built-in tool registration
# ---------------------------------------------------------------------------
from .attack_planner import AttackPlanner  # noqa: E402
from .containment_strategy import ContainmentStrategyEngine  # noqa: E402
from .evaluation import EvaluationEngine  # noqa: E402
from .simulation import SimulationEngine  # noqa: E402
from .twin_builder import TwinBuilder  # noqa: E402

tool_router.register(TwinBuilder())
tool_router.register(AttackPlanner())
tool_router.register(SimulationEngine())
tool_router.register(ContainmentStrategyEngine())
tool_router.register(EvaluationEngine())
