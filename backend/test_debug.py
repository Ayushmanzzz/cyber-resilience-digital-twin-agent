import json
import logging
import traceback

from app.agent.agent import DigitalTwinAgent

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(name)s] %(levelname)s %(message)s",
)

with open("app/data/sample_network.json") as f:
    network = json.load(f)

agent = DigitalTwinAgent()

try:
    result = agent.run(
        mission="Assess ransomware resilience",
        world_state=network,
    )
    print("\n=== FINAL STATE ===")
    print(result)
except Exception:
    traceback.print_exc()
