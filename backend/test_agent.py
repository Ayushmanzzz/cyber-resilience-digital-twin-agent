import json

from app.agent.agent import DigitalTwinAgent

with open("app/data/sample_network.json") as f:
    network = json.load(f)

agent = DigitalTwinAgent()

result = agent.run(
    mission="Assess ransomware resilience",
    world_state=network,
)

print(result)