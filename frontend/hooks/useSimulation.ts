import { useState, useCallback } from "react"
import type { Scenario, AgentResponse, BeforeAfterShape } from "@/lib/types"
import { simulateScenarios } from "@/lib/api/simulation"

interface SimulationState {
  scenarios: Scenario[]
  isRunning: boolean
  notification: { type: "success" | "error"; message: string } | null
  beforeAfter: BeforeAfterShape | null
}

export function useSimulation(
  result: AgentResponse | null,
  setResult: (result: AgentResponse | null) => void,
  refreshData: () => Promise<void>
) {
  const [state, setState] = useState<SimulationState>({
    scenarios: [],
    isRunning: false,
    notification: null,
    beforeAfter: null,
  })

  const addScenario = useCallback((scenario: Scenario) => {
    setState((prev) => ({ ...prev, scenarios: [...prev.scenarios, scenario] }))
  }, [])

  const removeScenario = useCallback((id: string) => {
    setState((prev) => ({
      ...prev,
      scenarios: prev.scenarios.filter((s) => s.id !== id),
    }))
  }, [])

  const runScenarios = useCallback(async () => {
    if (!result || state.scenarios.length === 0) return

    setState((prev) => ({ ...prev, isRunning: true, notification: null }))

    const prevEntryPoint = result.world_state?.entry_point ?? ""
    const prevRisk = result.evaluation ?? ""

    try {
      const data = await simulateScenarios(
        result.mission ?? "Baseline Analysis",
        (result.world_state ?? {}) as Record<string, unknown>,
        state.scenarios,
      )
      const first = data.results?.[0]

      if (first) {
        setState((prev) => ({
          ...prev,
          beforeAfter: { entryPoint: prevEntryPoint, risk: prevRisk },
          scenarios: prev.scenarios.map((s) => ({ ...s, status: "completed" as const })),
        }))

        setResult({
          ...result,
          evaluation: first.evaluation?.overall_risk ?? result.evaluation,
          recommendation: first.recommendation ?? result.recommendation,
          confidence: first.confidence ?? result.confidence,
          world_state: first.updated_world_state ?? result.world_state,
        })
      }

      setState((prev) => ({
        ...prev,
        notification: { type: "success", message: "Simulation completed successfully." },
      }))

      setTimeout(() => {
        setState((prev) => ({ ...prev, notification: null }))
      }, 4000)

      await refreshData()
    } catch (err) {
      setState((prev) => ({
        ...prev,
        notification: {
          type: "error",
          message: err instanceof Error ? err.message : "Simulation failed.",
        },
      }))
    } finally {
      setState((prev) => ({ ...prev, isRunning: false }))
    }
  }, [result, state.scenarios, setResult, refreshData])

  const clearNotification = useCallback(() => {
    setState((prev) => ({ ...prev, notification: null }))
  }, [])

  return {
    scenarios: state.scenarios,
    isRunning: state.isRunning,
    notification: state.notification,
    beforeAfter: state.beforeAfter,
    addScenario,
    removeScenario,
    runScenarios,
    clearNotification,
  }
}
