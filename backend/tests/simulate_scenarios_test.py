"""Integration tests for the ``POST /simulate-scenarios`` endpoint.

Verifies that the endpoint accepts a list of manual analyst scenarios,
runs the existing agent pipeline for each, and returns well-formed results
without crashing.
"""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from main import app

# ---------------------------------------------------------------------------
# Fixture – mock all LLM dependencies so tests never need a running model
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _mock_llm() -> None:
    reason_response = json.dumps({
        "required_information": [],
        "next_goal": "assess_ransomware_resilience",
    })
    hyp_response = json.dumps([])

    reason_patcher = patch("app.agent.llm.ChatOllama")
    hyp_patcher = patch("app.agent.hypothesis.ChatOllama")

    mock_reason = reason_patcher.start()
    mock_hyp = hyp_patcher.start()

    mock_reason.return_value.invoke.return_value.content = reason_response
    mock_hyp.return_value.invoke.return_value.content = hyp_response

    yield

    reason_patcher.stop()
    hyp_patcher.stop()


# ---------------------------------------------------------------------------
# Fixture – sample network payload
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def sample_world_state() -> dict:
    path = Path(__file__).resolve().parent.parent / "app" / "data" / "sample_network.json"
    with open(path) as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestSimulateScenarios:
    """Exercises the ``POST /simulate-scenarios`` endpoint."""

    def test_happy_path(
        self, sample_world_state: dict
    ) -> None:
        scenarios = [
            {
                "id": "S-1",
                "asset_id": "HR-PC",
                "attack_type": "ransomware",
                "created_by": "analyst",
                "status": "pending",
            },
            {
                "id": "S-2",
                "asset_id": "HR-Server",
                "attack_type": "credential_theft",
                "created_by": "analyst",
                "status": "pending",
            },
        ]

        with TestClient(app) as client:
            resp = client.post(
                "/simulate-scenarios",
                json={
                    "mission": "Assess ransomware resilience",
                    "world_state": sample_world_state,
                    "scenarios": scenarios,
                },
            )

        # ── HTTP status ──────────────────────────────────────────
        assert resp.status_code == 200, (
            f"Expected 200, got {resp.status_code}: {resp.text}"
        )

        body = resp.json()

        # ── Top-level structure ───────────────────────────────────
        assert "results" in body, "Missing 'results' key"
        assert isinstance(body["results"], list), "'results' must be a list"
        assert len(body["results"]) == 2, "Expected 2 scenario results"

        # ── Per-scenario verification ─────────────────────────────
        for idx, entry in enumerate(body["results"]):
            scenario_label = f"result[{idx}]"

            # Scenario echo
            assert "scenario" in entry, f"{scenario_label}: missing scenario"
            assert entry["scenario"]["id"] in ("S-1", "S-2")

            # World state (graph removed)
            assert "updated_world_state" in entry, (
                f"{scenario_label}: missing updated_world_state"
            )
            uws = entry["updated_world_state"]
            assert "graph" not in uws, (
                f"{scenario_label}: internal key 'graph' leaked into response"
            )

            # Simulation
            assert "simulation" in entry, (
                f"{scenario_label}: missing simulation"
            )
            sim = entry["simulation"]
            assert isinstance(sim, dict), (
                f"{scenario_label}: simulation must be a dict"
            )
            # The simulation engine always produces these keys
            for key in ("timelines", "total_assets_impacted",
                        "maximum_attack_depth", "experiment_results"):
                assert key in sim, (
                    f"{scenario_label}: simulation missing key '{key}'"
                )

            # Containment analysis
            assert "containment_analysis" in entry, (
                f"{scenario_label}: missing containment_analysis"
            )
            ca = entry["containment_analysis"]
            assert isinstance(ca, dict)

            # Evaluation
            assert "evaluation" in entry, (
                f"{scenario_label}: missing evaluation"
            )
            ev = entry["evaluation"]
            assert isinstance(ev, dict)
            assert "overall_risk" in ev, (
                f"{scenario_label}: evaluation missing 'overall_risk'"
            )
            assert "confidence" in ev, (
                f"{scenario_label}: evaluation missing 'confidence'"
            )

            # Recommendation
            assert "recommendation" in entry, (
                f"{scenario_label}: missing recommendation"
            )
            rec = entry["recommendation"]
            assert isinstance(rec, str) and len(rec) > 0, (
                f"{scenario_label}: recommendation is empty"
            )

            # Confidence
            assert "confidence" in entry, (
                f"{scenario_label}: missing confidence"
            )
            conf = entry["confidence"]
            assert isinstance(conf, (int, float)), (
                f"{scenario_label}: confidence must be numeric"
            )
            assert 0.0 <= conf <= 1.0, (
                f"{scenario_label}: confidence {conf} out of [0, 1]"
            )

    def test_empty_scenarios_list(
        self, sample_world_state: dict
    ) -> None:
        with TestClient(app) as client:
            resp = client.post(
                "/simulate-scenarios",
                json={
                    "mission": "Assess ransomware resilience",
                    "world_state": sample_world_state,
                    "scenarios": [],
                },
            )

        assert resp.status_code == 200
        body = resp.json()
        assert body["results"] == []

    def test_invalid_asset_id(
        self, sample_world_state: dict
    ) -> None:
        """A scenario targeting a non-existent asset must not crash."""
        scenarios = [
            {
                "id": "S-bad",
                "asset_id": "DOES_NOT_EXIST",
                "attack_type": "ransomware",
                "created_by": "analyst",
                "status": "pending",
            },
        ]

        with TestClient(app) as client:
            resp = client.post(
                "/simulate-scenarios",
                json={
                    "mission": "Assess ransomware resilience",
                    "world_state": sample_world_state,
                    "scenarios": scenarios,
                },
            )

        assert resp.status_code == 200, (
            f"Non-existent asset_id caused crash: {resp.text}"
        )
        body = resp.json()
        assert len(body["results"]) == 1
        entry = body["results"][0]
        # The agent still produces a recommendation even with no attack paths
        assert isinstance(entry["recommendation"], str)
        assert 0.0 <= entry["confidence"] <= 1.0
