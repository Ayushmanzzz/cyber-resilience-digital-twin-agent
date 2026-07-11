import logging
from copy import deepcopy
from dataclasses import asdict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import Any

from pydantic import BaseModel, model_validator

from app.agent.agent import DigitalTwinAgent
from app.tools.counterfactual_engine import run_counterfactual
from app.config import settings
from app.memory.twin_memory import twin_memory
from app.strategy.strategy_engine import get_roadmap

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))

app = FastAPI(title="Cyber Resilience Digital Twin Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MissionRequest(BaseModel):
    mission: str
    world_state: dict


class AgentResponse(BaseModel):
    mission: str
    evaluation: str
    recommendation: str
    confidence: float
    reasoning: str
    plan: list[str]
    world_state: dict
    attack_model: str = "generic"
    root_cause_analysis: dict | None = None
    predictive_risk: dict | None = None
    experiment_recommendations: list[dict] | None = None
    twin_intelligence: list[dict] | None = None


# ── Scenario parser models ──────────────────────────────────────────────────

class ParseScenarioRequest(BaseModel):
    description: str


class ParseScenarioResponse(BaseModel):
    name: str
    entry_point: str
    goal: str
    steps: list[str]


# ── Counterfactual models ───────────────────────────────────────────────────

class CounterfactualChange(BaseModel):
    change_type: str
    target_asset: str = ""
    source_asset: str = ""
    target_connection: str = ""


class CompareScenariosRequest(BaseModel):
    mission: str
    world_state: dict
    change: CounterfactualChange


# ── Scenario simulation models ──────────────────────────────────────────────

class Scenario(BaseModel):
    id: str
    name: str = ""
    entry_point: str = ""
    steps: list[str] = []
    goal: str = ""
    created_by: str = "analyst"
    status: str = "pending"

    @model_validator(mode="before")
    @classmethod
    def migrate_legacy(cls, data: Any) -> Any:
        if isinstance(data, dict):
            data["name"] = data.pop("attack_type", data.get("name", ""))
            data["entry_point"] = data.pop("asset_id", data.get("entry_point", ""))
            if not data.get("steps") and data.get("name"):
                data["steps"] = [data["name"]]
        return data


class SimulateScenariosRequest(BaseModel):
    mission: str
    world_state: dict
    scenarios: list[Scenario]


class ScenarioSimulationResult(BaseModel):
    scenario: Scenario
    updated_world_state: dict
    simulation: dict
    containment_analysis: dict
    evaluation: dict
    recommendation: str
    confidence: float
    root_cause_analysis: dict | None = None
    predictive_risk: dict | None = None
    experiment_recommendations: list[dict] | None = None
    twin_intelligence: list[dict] | None = None


class SimulateScenariosResponse(BaseModel):
    results: list[ScenarioSimulationResult]


_INTERNAL_KEYS = frozenset({"graph"})


def _clean_world_state(ws: dict) -> dict:
    cleaned = deepcopy(ws)
    for key in _INTERNAL_KEYS:
        cleaned.pop(key, None)
    return cleaned


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/run-agent")
async def run_agent(req: MissionRequest):
    agent = DigitalTwinAgent()
    result = agent.run(mission=req.mission, world_state=req.world_state)

    twin_memory.update_from_agent_result(result)

    root_cause = result.get("root_cause_analysis")
    predictive_risk = result.get("predictive_risk")
    experiment_recs = result.get("experiment_recommendations")
    twin_intel = result.get("twin_intelligence")

    return AgentResponse(
        mission=result["mission"],
        evaluation=result["evaluation"],
        recommendation=result["recommendation"],
        confidence=result["confidence"],
        reasoning=result["reasoning"],
        plan=result["plan"],
        world_state=_clean_world_state(result["world_state"]),
        attack_model=result.get("attack_model", "generic"),
        root_cause_analysis=asdict(root_cause) if root_cause else None,
        predictive_risk=asdict(predictive_risk) if predictive_risk else None,
        experiment_recommendations=(
            [asdict(r) for r in experiment_recs] if experiment_recs else None
        ),
        twin_intelligence=(
            [asdict(i) for i in twin_intel] if twin_intel else None
        ),
    )


@app.post("/simulate-scenarios")
async def simulate_scenarios(req: SimulateScenariosRequest):
    """Run one simulation per scenario using the existing agent pipeline.

    For each scenario the incoming ``world_state`` is cloned,
    ``entry_point`` is set to the scenario's ``asset_id``, and
    ``scenario_metadata`` is injected so downstream tools can
    reference the attack type.  The agent pipeline executes once
    per scenario.
    """
    agent = DigitalTwinAgent()
    results: list[ScenarioSimulationResult] = []

    for scenario in req.scenarios:
        ws = deepcopy(req.world_state)
        ws["entry_point"] = scenario.entry_point
        ws["scenario_metadata"] = {
            "scenario_id": scenario.id,
            "scenario_name": scenario.name,
            "entry_point": scenario.entry_point,
            "goal": scenario.goal,
            "steps": scenario.steps,
        }

        state = agent.run(mission=req.mission, world_state=ws)
        final_ws = _clean_world_state(state["world_state"])

        root_cause = state.get("root_cause_analysis")
        predictive_risk = state.get("predictive_risk")
        experiment_recs = state.get("experiment_recommendations")
        twin_intel = state.get("twin_intelligence")

        results.append(
            ScenarioSimulationResult(
                scenario=scenario,
                updated_world_state=final_ws,
                simulation=final_ws.get("simulation", {}),
                containment_analysis=final_ws.get("containment_analysis", {}),
                evaluation=final_ws.get("evaluation", {}),
                recommendation=state.get("recommendation", ""),
                confidence=state.get("confidence", 0.0),
                root_cause_analysis=asdict(root_cause) if root_cause else None,
                predictive_risk=asdict(predictive_risk) if predictive_risk else None,
                experiment_recommendations=(
                    [asdict(r) for r in experiment_recs] if experiment_recs else None
                ),
                twin_intelligence=(
                    [asdict(i) for i in twin_intel] if twin_intel else None
                ),
            )
        )

    for r in results:
        twin_memory.update_from_scenario_result(r.model_dump())

    return SimulateScenariosResponse(results=results)


@app.post("/compare-scenarios")
async def compare_scenarios(req: CompareScenariosRequest):
    result = run_counterfactual(
        mission=req.mission,
        world_state=req.world_state,
        change=req.change.model_dump(),
    )
    return result


@app.get("/twin-memory")
async def get_twin_memory():
    return twin_memory.get_summary()


@app.get("/security-roadmap")
async def security_roadmap():
    return get_roadmap(twin_memory.get_raw_frequencies())


@app.post("/parse-scenario")
async def parse_scenario(req: ParseScenarioRequest):
    from app.tools.scenario_parser import parse_scenario_description

    result = parse_scenario_description(req.description)
    return ParseScenarioResponse(**result)
