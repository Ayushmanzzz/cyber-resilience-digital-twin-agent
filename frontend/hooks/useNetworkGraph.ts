import { useState, useCallback, useMemo } from "react"
import type { AssetNodeData } from "@/components/AssetNode"
import type { Scenario, AgentResponse, SimulationShape, EvaluationShape } from "@/lib/types"

interface NetworkGraphState {
  selectedNode: AssetNodeData | null
}

export function useNetworkGraph(result: AgentResponse | null, scenarios: Scenario[]) {
  const [state, setState] = useState<NetworkGraphState>({
    selectedNode: null,
  })

  const worldState = result?.world_state
  const assets = worldState?.assets ?? []
  const entryPoint = worldState?.entry_point
  const target = worldState?.target

  const attackPaths = useMemo(() => {
    return worldState?.attack_paths ?? []
  }, [worldState])

  const simulationData = useMemo(() => {
    const sim = worldState?.simulation
    if (!sim) return undefined
    const rawTimelines = sim.timelines
    const timelines = Array.isArray(rawTimelines) ? rawTimelines.flat() : []
    return {
      timelines,
      total_assets_impacted: sim.total_assets_impacted ?? 0,
      maximum_attack_depth: sim.maximum_attack_depth ?? 0,
      critical_assets_impacted: sim.critical_assets_impacted ?? 0,
    }
  }, [worldState])

  const evaluationData = useMemo(() => {
    return worldState?.evaluation
  }, [worldState])

  const scenarioMetadata = useMemo(() => {
    return worldState?.scenario_metadata
  }, [worldState])

  const compromisedAssetIds = useMemo(() => {
    if (!simulationData?.timelines) return new Set<string>()
    return new Set(simulationData.timelines.map((t) => t.asset))
  }, [simulationData])

  const scenarioAssetIds = useMemo(
    () => new Set(scenarios.map((s) => s.entry_point)),
    [scenarios],
  )

  const selectNode = useCallback((node: AssetNodeData) => {
    setState({ selectedNode: node })
  }, [])

  const clearSelectedNode = useCallback(() => {
    setState({ selectedNode: null })
  }, [])

  return {
    selectedNode: state.selectedNode,
    assets,
    entryPoint,
    target,
    attackPaths,
    simulationData,
    evaluationData,
    scenarioMetadata,
    compromisedAssetIds,
    scenarioAssetIds,
    selectNode,
    clearSelectedNode,
  }
}
