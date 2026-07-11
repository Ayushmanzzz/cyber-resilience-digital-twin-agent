import { useState, useCallback } from "react"
import type { AgentResponse, WorldStateShape } from "@/lib/types"
import { runAgent } from "@/lib/api/agent"

interface AgentState {
  result: AgentResponse | null
  loading: boolean
  error: string | null
}

export function useAgent() {
  const [state, setState] = useState<AgentState>({
    result: null,
    loading: false,
    error: null,
  })

  const executeAgent = useCallback(async (mission: string, worldState?: Record<string, unknown>) => {
    setState((prev) => ({ ...prev, loading: true, error: null }))

    try {
      const data = await runAgent(mission, worldState ?? {})
      setState({ result: data, loading: false, error: null })
      return data
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Failed to run agent"
      setState((prev) => ({ ...prev, loading: false, error: errorMessage }))
      throw err
    }
  }, [])

  const setResult = useCallback((result: AgentResponse | null) => {
    setState((prev) => ({ ...prev, result }))
  }, [])

  const worldState = state.result?.world_state
  const assets = worldState?.assets ?? []
  const entryPoint = worldState?.entry_point
  const target = worldState?.target

  return {
    result: state.result,
    loading: state.loading,
    error: state.error,
    runAgent: executeAgent,
    setResult,
    worldState,
    assets,
    entryPoint,
    target,
  }
}
