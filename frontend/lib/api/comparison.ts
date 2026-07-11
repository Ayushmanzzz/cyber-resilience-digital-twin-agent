import { API_BASE_URL } from "./config"
import type { CounterfactualResponse } from "@/lib/types"

export async function compareScenarios(
  mission: string,
  worldState: Record<string, unknown>,
  change: Record<string, unknown>,
): Promise<CounterfactualResponse> {
  const res = await fetch(`${API_BASE_URL}/compare-scenarios`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mission, world_state: worldState, change }),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Server error: ${res.status}`)
  }
  return res.json()
}
