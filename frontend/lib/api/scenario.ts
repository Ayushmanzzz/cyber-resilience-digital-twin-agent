import { API_BASE_URL } from "./config"

export async function parseScenario(description: string): Promise<Record<string, unknown>> {
  const res = await fetch(`${API_BASE_URL}/parse-scenario`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ description }),
  })
  if (!res.ok) {
    throw new Error("Parse request failed")
  }
  return res.json()
}
