"""Edge case and stability tests for the Cyber Resilience Agent.

Every test verifies that the agent handles valid but edge-case
``world_state`` inputs gracefully — never crashes, always produces
a recommendation, and keeps confidence in the [0, 1] range.
"""

from __future__ import annotations

import json
from typing import Any
from unittest.mock import MagicMock, patch

import networkx as nx
import pytest

from app.agent.agent import DigitalTwinAgent
from app.agent.curiosity import Question, generate_questions
from app.agent.experiment import Experiment, design_experiments
from app.agent.experiment_analysis import ExperimentAnalysis, analyze_experiments
from app.agent.hypothesis import Hypothesis, generate_hypotheses
from app.agent.state import AgentState
from app.agent.twin_context import TwinContext, build_twin_context
from app.tools.attack_planner import AttackPlanner
from app.tools.containment_strategy import ContainmentStrategyEngine
from app.tools.evaluation import EvaluationEngine
from app.tools.simulation import SimulationEngine
from app.tools.twin_builder import TwinBuilder

# ======================================================================
# Helpers
# ======================================================================

_DEFAULT_MISSION = "Assess ransomware resilience"


def _make_state(world_state: dict[str, Any]) -> AgentState:
    """Build a minimal ``AgentState`` for unit-testing individual tools."""
    return {
        "mission": _DEFAULT_MISSION,
        "world_state": world_state,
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
        "attack_model": "ransomware",
    }


# ======================================================================
# Fixture — mock all LLM dependencies so tests never need a running model
# ======================================================================

@pytest.fixture(autouse=True)
def _mock_llm() -> None:
    """Mock every LLM call the agent makes during a full workflow run.

    Patching both ``ChatOllama`` imports ensures the ``ReasoningEngine``
    and ``generate_hypotheses`` both receive deterministic responses.
    """
    reason_response = json.dumps({
        "required_information": [],
        "next_goal": "assess_ransomware_resilience",
    })
    hyp_response = json.dumps([])  # no hypotheses → no experiments → safe

    reason_patcher = patch("app.agent.llm.ChatOllama")
    hyp_patcher = patch("app.agent.hypothesis.ChatOllama")

    mock_reason_llm = reason_patcher.start()
    mock_hyp_llm = hyp_patcher.start()

    mock_reason_llm.return_value.invoke.return_value.content = reason_response
    mock_hyp_llm.return_value.invoke.return_value.content = hyp_response

    yield

    reason_patcher.stop()
    hyp_patcher.stop()


# ======================================================================
# Edge-case world states
# ======================================================================

EMPTY_NETWORK: dict[str, Any] = {}
"""No assets, no entry point, no target — fully empty state."""

SINGLE_ASSET: dict[str, Any] = {
    "assets": [{"id": "Server-A", "type": "Server", "critical": True}],
    "entry_point": "Server-A",
    "target": "Server-A",
}
"""Single node that is both entry and target."""

INVALID_ENTRY_POINT: dict[str, Any] = {
    "assets": [
        {"id": "A", "type": "Laptop", "connected_to": ["B"]},
        {"id": "B", "type": "Server", "critical": True, "connected_to": []},
    ],
    "entry_point": "NONEXISTENT",
    "target": "B",
}
"""entry_point references an asset that does not exist in the graph."""

INVALID_TARGET: dict[str, Any] = {
    "assets": [
        {"id": "A", "type": "Laptop", "connected_to": ["B"]},
        {"id": "B", "type": "Server", "critical": True, "connected_to": []},
    ],
    "entry_point": "A",
    "target": "NONEXISTENT",
}
"""target references an asset that does not exist in the graph."""

MULTIPLE_PATHS: dict[str, Any] = {
    "assets": [
        {"id": "FW", "type": "Firewall", "connected_to": ["DMZ-1", "DMZ-2"]},
        {"id": "DMZ-1", "type": "Server", "connected_to": ["DB"]},
        {"id": "DMZ-2", "type": "Server", "connected_to": ["DB"]},
        {"id": "DB", "type": "Database", "critical": True, "connected_to": []},
    ],
    "entry_point": "FW",
    "target": "DB",
}
"""Two distinct paths FW -> DMZ-1 -> DB and FW -> DMZ-2 -> DB."""

MISSING_CONNECTED_TO: dict[str, Any] = {
    "assets": [
        {"id": "A", "type": "Laptop"},  # no ``connected_to`` key at all
        {"id": "B", "type": "Server", "critical": True, "connected_to": []},
    ],
    "entry_point": "A",
    "target": "B",
}
"""Assets that lack the optional ``connected_to`` field."""

MISSING_FIELDS: dict[str, Any] = {
    "assets": [
        {"id": "Laptop-1"},  # no ``type``, ``critical``, ``connected_to``
        {"id": "Server-1", "critical": True},
    ],
    "entry_point": "Laptop-1",
    "target": "Server-1",
}
"""Assets with minimal optional fields."""

EMPTY_SECURITY_CONTROLS: dict[str, Any] = {
    "assets": [
        {"id": "A", "type": "Laptop", "critical": True, "connected_to": []},
    ],
    "entry_point": "A",
    "target": "A",
}
"""Only one asset, no security controls defined anywhere."""

NO_GRAPH_KEY: dict[str, Any] = {
    "assets": [
        {"id": "X", "type": "Router", "connected_to": ["Y"]},
        {"id": "Y", "type": "Server", "critical": True, "connected_to": []},
    ],
    "entry_point": "X",
    "target": "Y",
}
"""Normal network — tools must not crash when graph key is absent initially."""

# ======================================================================
# Module-level unit tests
# ======================================================================


class TestTwinContextEdgeCases:
    """``build_twin_context`` must never crash on empty / partial input."""

    @pytest.mark.parametrize(
        "ws",
        [
            {},
            {"assets": []},
            {"assets": None},
            {"assets": [{}]},            # asset with no id
            {"assets": [{"id": "A"}]},   # minimal asset
            {"entry_point": None},
            {"target": None},
        ],
    )
    def test_build_never_crashes(self, ws: dict[str, Any]) -> None:
        tc = build_twin_context(ws)
        assert isinstance(tc, TwinContext)

    def test_empty_world_state(self) -> None:
        tc = build_twin_context({})
        assert tc.critical_assets == []
        assert tc.entry_points == []
        assert tc.high_value_targets == []
        assert tc.internet_facing_assets == []
        assert tc.security_controls == []
        assert isinstance(tc.observations, list)

    def test_empty_assets_list(self) -> None:
        tc = build_twin_context({"assets": []})
        assert tc.critical_assets == []

    def test_asset_missing_optional_fields(self) -> None:
        tc = build_twin_context({
            "assets": [
                {"id": "A"},                         # no type, critical, etc.
                {"id": "B", "critical": True},       # no connected_to
            ]
        })
        # Both assets should be present; critical_assets only contains B
        assert len(tc.critical_assets) == 1

    def test_none_values_in_world_state(self) -> None:
        tc = build_twin_context({
            "assets": None,
            "entry_point": None,
            "target": None,
            "internet_facing_assets": None,
        })
        assert isinstance(tc, TwinContext)

    def test_non_list_assets(self) -> None:
        tc = build_twin_context({"assets": "not_a_list"})
        assert tc.critical_assets == []


class TestCuriosityEdgeCases:
    """``generate_questions`` must accept empty/fringe TwinContext."""

    def test_empty_twin_context(self) -> None:
        tc = TwinContext()
        questions = generate_questions(tc)
        # Rule 5 (no security controls) always fires
        assert len(questions) >= 1

    def test_no_critical_assets(self) -> None:
        tc = TwinContext(critical_assets=[])
        questions = generate_questions(tc)
        assert all(q.category != "critical_asset_protection" for q in questions)

    def test_no_entry_points(self) -> None:
        tc = TwinContext(entry_points=[])
        questions = generate_questions(tc)
        assert all(q.category != "attack_path_analysis" for q in questions)

    def test_no_security_controls(self) -> None:
        tc = TwinContext(security_controls=[])
        questions = generate_questions(tc)
        assert any(q.category == "security_gap" for q in questions)

    def test_all_empty(self) -> None:
        tc = TwinContext(
            critical_assets=[],
            entry_points=[],
            high_value_targets=[],
            internet_facing_assets=[],
            trust_boundaries=[],
            network_segments=[],
            security_controls=[],
        )
        questions = generate_questions(tc)
        # Only the security-gap question should appear
        assert len(questions) == 1
        assert questions[0].category == "security_gap"

    def test_questions_have_expected_structure(self) -> None:
        tc = TwinContext(entry_points=["FW"])
        questions = generate_questions(tc)
        for q in questions:
            assert isinstance(q.id, str) and q.id.startswith("Q")
            assert isinstance(q.category, str)
            assert isinstance(q.priority, str)
            assert isinstance(q.text, str) and len(q.text) > 0
            assert isinstance(q.reason, str) and len(q.reason) > 0
            assert isinstance(q.related_assets, list)


class TestHypothesisEdgeCases:
    """``generate_hypotheses`` must handle empty / fringe inputs."""

    def test_empty_questions(self) -> None:
        tc = TwinContext()
        hyps = generate_hypotheses([], tc)
        assert hyps == []

    def test_empty_questions_with_empty_context(self) -> None:
        hyps = generate_hypotheses([], TwinContext())
        assert hyps == []


class TestExperimentEdgeCases:
    """``design_experiments`` must handle empty hypotheses."""

    def test_empty_hypotheses(self) -> None:
        exps = design_experiments([])
        assert exps == []

    def test_single_hypothesis(self) -> None:
        h = Hypothesis(
            id="H1",
            question_id="Q1",
            statement="The database can be compromised.",
            confidence=0.8,
            assumptions=["Network connectivity exists"],
            affected_assets=["DB"],
        )
        exps = design_experiments([h])
        assert len(exps) == 1
        exp = exps[0]
        assert isinstance(exp.id, str) and exp.id.startswith("E")
        assert isinstance(exp.objective, str) and len(exp.objective) > 0
        assert isinstance(exp.simulation_type, str)
        assert isinstance(exp.required_assets, list)

    def test_hypothesis_with_empty_assets(self) -> None:
        h = Hypothesis(
            id="H1",
            question_id="Q1",
            statement="A vulnerability exists.",
            confidence=0.5,
            assumptions=[],
            affected_assets=[],
        )
        exps = design_experiments([h])
        assert len(exps) == 1
        assert exps[0].required_assets == []


class TestExperimentAnalysisEdgeCases:
    """``analyze_experiments`` must handle empty / partial results."""

    def test_empty_results(self) -> None:
        analysis = analyze_experiments([])
        assert analysis.total_experiments == 0
        assert analysis.summary == "No experiments were executed."

    def test_no_successful_experiments(self) -> None:
        results = [
            {"experiment_id": "E1", "success": False, "affected_assets": []},
        ]
        analysis = analyze_experiments(results)
        assert analysis.total_experiments == 1
        assert analysis.successful_experiments == 0
        assert analysis.failed_experiments == 1

    def test_all_successful(self) -> None:
        results = [
            {"experiment_id": "E1", "success": True, "affected_assets": ["A"]},
            {"experiment_id": "E2", "success": True, "affected_assets": ["A", "B"]},
        ]
        analysis = analyze_experiments(results)
        assert analysis.total_experiments == 2
        assert analysis.successful_experiments == 2
        assert analysis.failed_experiments == 0

    def test_missing_keys_in_result(self) -> None:
        results = [{}]  # missing experiment_id, success, affected_assets
        analysis = analyze_experiments(results)
        assert analysis.total_experiments == 1
        assert analysis.highest_impact_experiment == ""


# ======================================================================
# Tool-level edge-case tests
# ======================================================================


class TestTwinBuilderEdgeCases:
    TOOL = TwinBuilder()

    @pytest.mark.parametrize(
        "ws",
        [
            {},
            {"assets": []},
            {"assets": None},
            {"assets": [{}]},            # no id
            {"assets": [{"id": "A"}]},   # minimal
            {"assets": [{"id": "A", "connected_to": None}]},
        ],
    )
    def test_execute_never_crashes(self, ws: dict[str, Any]) -> None:
        state = _make_state(ws)
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert "graph" in state["world_state"]

    def test_empty_assets(self) -> None:
        state = _make_state({"assets": []})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        g: nx.Graph = state["world_state"]["graph"]
        assert g.number_of_nodes() == 0
        assert g.number_of_edges() == 0

    def test_missing_connected_to(self) -> None:
        state = _make_state({
            "assets": [
                {"id": "A"},  # no connected_to key
                {"id": "B", "connected_to": []},
            ]
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        g = state["world_state"]["graph"]
        assert g.number_of_nodes() == 2
        assert g.number_of_edges() == 0


class TestAttackPlannerEdgeCases:
    TOOL = AttackPlanner()

    def test_no_graph_key(self) -> None:
        state = _make_state({"entry_point": "X", "target": "Y"})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"].get("attack_paths") == []

    def test_empty_graph(self) -> None:
        state = _make_state({
            "graph": nx.Graph(),
            "entry_point": "X",
            "target": "Y",
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"]["attack_paths"] == []

    def test_no_entry_point(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({"graph": g, "target": "A"})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"]["attack_paths"] == []

    def test_no_target(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({"graph": g, "entry_point": "A"})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"]["attack_paths"] == []

    def test_entry_point_not_in_graph(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({
            "graph": g,
            "entry_point": "NONEXISTENT",
            "target": "A",
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"]["attack_paths"] == []

    def test_target_not_in_graph(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({
            "graph": g,
            "entry_point": "A",
            "target": "NONEXISTENT",
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert state["world_state"]["attack_paths"] == []

    def test_single_node_graph_same_entry_target(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({
            "graph": g,
            "entry_point": "A",
            "target": "A",
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        self._validate_paths(state)

    def test_multiple_paths(self) -> None:
        g = nx.Graph()
        g.add_edges_from([
            ("FW", "DMZ-1"),
            ("FW", "DMZ-2"),
            ("DMZ-1", "DB"),
            ("DMZ-2", "DB"),
        ])
        state = _make_state({
            "graph": g,
            "entry_point": "FW",
            "target": "DB",
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        assert len(state["world_state"]["attack_paths"]) == 2

    def _validate_paths(self, state: AgentState) -> None:
        paths = state["world_state"].get("attack_paths", [])
        assert isinstance(paths, list)


class TestSimulationEdgeCases:
    TOOL = SimulationEngine()

    def test_no_attack_paths(self) -> None:
        state = _make_state({"attack_paths": []})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        sim = state["world_state"].get("simulation", {})
        assert sim.get("timelines") == []
        assert sim.get("total_assets_impacted") == 0
        assert sim.get("maximum_attack_depth") == 0

    def test_empty_experiments(self) -> None:
        state = _make_state({
            "attack_paths": [["A", "B"]],
            "graph": None,
            "experiments": [],
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        sim = state["world_state"]["simulation"]
        assert sim["experiment_results"] == []

    def test_single_path(self) -> None:
        g = nx.Graph()
        g.add_edge("A", "B")
        nx.set_node_attributes(g, {"A": {"critical": False}, "B": {"critical": True}})
        state = _make_state({
            "attack_paths": [["A", "B"]],
            "graph": g,
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        sim = state["world_state"]["simulation"]
        assert len(sim["timelines"]) == 1
        assert sim["total_assets_impacted"] == 2
        assert sim["maximum_attack_depth"] == 2

    def test_attack_paths_with_nodes_not_in_graph(self) -> None:
        g = nx.Graph()
        g.add_node("A")
        state = _make_state({
            "attack_paths": [["A", "B"]],  # B not in graph
            "graph": g,
        })
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        sim = state["world_state"]["simulation"]
        assert len(sim["timelines"]) == 1


class TestContainmentEdgeCases:
    TOOL = ContainmentStrategyEngine()

    def test_no_simulation(self) -> None:
        state = _make_state({})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        analysis = state["world_state"].get("containment_analysis", {})
        strategies = analysis.get("strategies", [])
        # Enable MFA and Block Lateral Movement are always emitted
        assert len(strategies) >= 2
        for s in strategies:
            assert "name" in s
            assert "estimated_assets_saved" in s
            assert s["estimated_assets_saved"] >= 0

    def test_no_impact(self) -> None:
        state = _make_state({
            "world_state": {
                "simulation": {
                    "timelines": [],
                    "total_assets_impacted": 0,
                    "maximum_attack_depth": 0,
                    "critical_assets_impacted": 0,
                }
            }
        })
        # Rebuild state properly
        state["world_state"]["simulation"] = {
            "timelines": [],
            "total_assets_impacted": 0,
            "maximum_attack_depth": 0,
            "critical_assets_impacted": 0,
        }
        result = self.TOOL.execute(state)
        assert result["status"] == "success"

    def test_full_simulation_data(self) -> None:
        state = _make_state({})
        state["world_state"]["simulation"] = {
            "timelines": [["A", "B", "C"]],
            "total_assets_impacted": 3,
            "maximum_attack_depth": 3,
            "critical_assets_impacted": 1,
        }
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        strategies = state["world_state"]["containment_analysis"]["strategies"]
        assert len(strategies) >= 3  # MFA + BlockLateral + possibly NetworkSeg


class TestEvaluationEdgeCases:
    TOOL = EvaluationEngine()

    def test_no_data(self) -> None:
        state = _make_state({})
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        ev = state["world_state"].get("evaluation", {})
        assert "overall_risk" in ev
        assert "confidence" in ev
        assert 0.0 <= ev["confidence"] <= 1.0

    def test_empty_simulation_empty_containment(self) -> None:
        state = _make_state({})
        state["world_state"]["simulation"] = {}
        state["world_state"]["containment_analysis"] = {"strategies": []}
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        ev = state["world_state"]["evaluation"]
        assert ev["confidence"] == 0.0  # no data

    def test_high_risk_scenario(self) -> None:
        state = _make_state({})
        state["world_state"]["simulation"] = {
            "timelines": [["A", "B", "C", "D", "E"]],
            "maximum_attack_depth": 5,
        }
        state["world_state"]["containment_analysis"] = {
            "strategies": [{
                "name": "Test",
                "estimated_assets_saved": 1,
                "new_attack_depth": 3,
                "estimated_downtime": "Low",
            }]
        }
        result = self.TOOL.execute(state)
        assert result["status"] == "success"
        ev = state["world_state"]["evaluation"]
        assert ev["overall_risk"] == "HIGH"
        assert ev["confidence"] == 0.85  # has data
        assert ev["best_strategy"] is not None

    def test_confidence_bounds(self) -> None:
        state = _make_state({})
        self.TOOL.execute(state)
        ev = state["world_state"]["evaluation"]
        assert 0.0 <= ev["confidence"] <= 1.0


# ======================================================================
# Full-agent integration tests
# ======================================================================


class TestFullAgentEdgeCases:
    """Run the compiled ``DigitalTwinAgent`` against every edge case.

    Each test verifies:

    * No exception is raised (the agent never crashes on valid input).
    * A recommendation string is present and non-empty.
    * The confidence score is a float in [0.0, 1.0].
    """

    @pytest.mark.parametrize(
        ("world_state", "scenario"),
        [
            (EMPTY_NETWORK, "empty_network"),
            (SINGLE_ASSET, "single_asset"),
            (INVALID_ENTRY_POINT, "invalid_entry_point"),
            (INVALID_TARGET, "invalid_target"),
            (MULTIPLE_PATHS, "multiple_paths"),
            (MISSING_CONNECTED_TO, "missing_connected_to"),
            (MISSING_FIELDS, "missing_fields"),
            (EMPTY_SECURITY_CONTROLS, "empty_security_controls"),
            (NO_GRAPH_KEY, "no_graph_key"),
        ],
    )
    def test_agent_completes(
        self, world_state: dict[str, Any], scenario: str
    ) -> None:
        agent = DigitalTwinAgent()

        try:
            result = agent.run(mission=_DEFAULT_MISSION, world_state=world_state)
        except Exception as exc:
            pytest.fail(
                f"Agent crashed on '{scenario}': {type(exc).__name__}: {exc}"
            )

        # --- Acceptance criteria checks ---
        assert "recommendation" in result, (
            f"'{scenario}': no 'recommendation' in result"
        )
        rec = result["recommendation"]
        assert isinstance(rec, str) and len(rec) > 0, (
            f"'{scenario}': recommendation is empty"
        )

        conf = result.get("confidence")
        assert conf is not None, f"'{scenario}': confidence is None"
        assert isinstance(conf, (int, float)), (
            f"'{scenario}': confidence type={type(conf).__name__}"
        )
        assert 0.0 <= conf <= 1.0, (
            f"'{scenario}': confidence {conf} out of [0, 1]"
        )

        # --- Workflow completion check ---
        assert "reasoning" in result, f"'{scenario}': missing reasoning"
        assert "plan" in result, f"'{scenario}': missing plan"

    def test_empty_network_yields_valid_output(self) -> None:
        agent = DigitalTwinAgent()
        result = agent.run(mission=_DEFAULT_MISSION, world_state={})
        assert "recommendation" in result
        assert 0.0 <= result["confidence"] <= 1.0

    def test_single_asset_yields_valid_output(self) -> None:
        agent = DigitalTwinAgent()
        result = agent.run(mission=_DEFAULT_MISSION, world_state=SINGLE_ASSET)
        assert "recommendation" in result
        assert 0.0 <= result["confidence"] <= 1.0

    def test_multiple_paths_yields_higher_confidence(self) -> None:
        agent = DigitalTwinAgent()
        result = agent.run(mission=_DEFAULT_MISSION, world_state=MULTIPLE_PATHS)
        assert result["confidence"] > 0.0

    def test_scenario_logged_on_failure(self) -> None:
        """If any scenario crashes, the scenario name is included in the
        assertion message so debugging is straightforward."""
        for name, ws in [
            ("empty", EMPTY_NETWORK),
            ("single", SINGLE_ASSET),
            ("bad_entry", INVALID_ENTRY_POINT),
            ("bad_target", INVALID_TARGET),
            ("multi_path", MULTIPLE_PATHS),
            ("no_conn", MISSING_CONNECTED_TO),
            ("no_fields", MISSING_FIELDS),
            ("no_controls", EMPTY_SECURITY_CONTROLS),
        ]:
            agent = DigitalTwinAgent()
            try:
                result = agent.run(mission=_DEFAULT_MISSION, world_state=ws)
                assert isinstance(result["recommendation"], str)
                assert 0.0 <= result["confidence"] <= 1.0
            except Exception as exc:
                pytest.fail(f"Agent crashed on '{name}': {exc}")
