import { API_BASE_URL } from "./config"
import type { AgentResponse, TwinMemorySummary, RoadmapResponse } from "@/lib/types"

export async function runAgent(mission: string, worldState: Record<string, unknown>): Promise<AgentResponse> {
  const res = await fetch(`${API_BASE_URL}/run-agent`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ mission, world_state: worldState }),
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Server error: ${res.status}`)
  }
  return res.json()
}

export async function fetchTwinMemory(): Promise<TwinMemorySummary | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/twin-memory`)
    if (res.ok) return res.json()
    return null
  } catch {
    return null
  }
}

export async function fetchRoadmap(): Promise<RoadmapResponse | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/security-roadmap`)
    if (res.ok) return res.json()
    return null
  } catch {
    return null
  }
}
