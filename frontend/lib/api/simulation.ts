import { API_BASE_URL } from "./config"
import type { Scenario } from "@/lib/types"

interface SimulateScenariosResult {
  results?: Array<{
    evaluation?: { overall_risk: string }
    recommendation?: string
    confidence?: number
    updated_world_state?: Record<string, unknown>
  }>
}

export async function simulateScenarios(
  mission: string,
  worldState: Record<string, unknown>,
  scenarios: Scenario[],
): Promise<SimulateScenariosResult> {
  const res = await fetch(`${API_BASE_URL}/simulate-scenarios`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mission, world_state: worldState, scenarios }),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Server error: ${res.status}`)
  }
  return res.json()
}
