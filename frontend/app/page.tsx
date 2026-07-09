"use client"

import { useCallback, useEffect, useMemo, useState } from "react"
import { MissionForm } from "@/components/MissionForm"
import { ResultCard } from "@/components/ResultCard"
import { NetworkGraph } from "@/components/NetworkGraph"
import { NodeInspector } from "@/components/NodeInspector"
import { ScenarioQueue } from "@/components/ScenarioQueue"
import { SimulationResults } from "@/components/SimulationResults"
import { WhatIfPanel } from "@/components/WhatIfPanel"
import { type AssetNodeData } from "@/components/AssetNode"
import { type Scenario } from "@/lib/types"
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert"
import { AlertCircle, CheckCircle2 } from "lucide-react"

interface AgentResponse {
  evaluation: string
  confidence: number
  plan: string[]
  recommendation: string
  mission: string
  world_state?: {
    assets?: Array<{
      id: string
      type?: string
      critical?: boolean
      connected_to?: string[]
    }>
    entry_point?: string
    target?: string
  }
}

export default function Home() {
  const [result, setResult] = useState<AgentResponse | null>(null)
  const [selectedNode, setSelectedNode] = useState<AssetNodeData | null>(null)
  const [scenarios, setScenarios] = useState<Scenario[]>([])
  const [isRunning, setIsRunning] = useState(false)
  const [notification, setNotification] = useState<{ type: "success" | "error"; message: string } | null>(null)
  const [beforeAfter, setBeforeAfter] = useState<{ entryPoint: string; risk: string } | null>(null)
  const [twinMemory, setTwinMemory] = useState<any>(null)
  const [roadmap, setRoadmap] = useState<any>(null)

  const fetchTwinMemory = useCallback(async () => {
    try {
      const res = await fetch("http://localhost:8000/twin-memory")
      if (res.ok) {
        setTwinMemory(await res.json())
      }
    } catch {
      // silently ignore
    }
  }, [])

  const fetchRoadmap = useCallback(async () => {
    try {
      const res = await fetch("http://localhost:8000/security-roadmap")
      if (res.ok) {
        setRoadmap(await res.json())
      }
    } catch {
      // silently ignore
    }
  }, [])

  useEffect(() => {
    fetchTwinMemory()
    fetchRoadmap()
  }, [fetchTwinMemory, fetchRoadmap])

  const worldState = result?.world_state
  const assets = worldState?.assets ?? []
  const entryPoint = worldState?.entry_point
  const target = worldState?.target

  const attackPaths = useMemo(() => {
    return ((worldState as any)?.attack_paths as string[][]) ?? []
  }, [worldState])

  const simulationData = useMemo(() => {
    const sim: Record<string, unknown> | undefined = (worldState as any)?.simulation
    if (!sim) return undefined
    const rawTimelines = sim.timelines
    const timelines = Array.isArray(rawTimelines) ? rawTimelines.flat() : []
    return {
      timelines,
      total_assets_impacted: (sim.total_assets_impacted as number) ?? 0,
      maximum_attack_depth: (sim.maximum_attack_depth as number) ?? 0,
      critical_assets_impacted: (sim.critical_assets_impacted as number) ?? 0,
    }
  }, [worldState])

  const evaluationData = useMemo(() => {
    return (worldState as any)?.evaluation as
      | {
          overall_risk: string
          confidence: number
          best_strategy: {
            name: string
            estimated_assets_saved: number
            new_attack_depth: number
            estimated_downtime: string
          } | null
        }
      | undefined
  }, [worldState])

  const scenarioMetadata = useMemo(() => {
    return (worldState as any)?.scenario_metadata as
      | { scenario_id: string; scenario_name: string; entry_point: string; goal: string; steps: string[] }
      | undefined
  }, [worldState])

  const compromisedAssetIds = useMemo(() => {
    if (!simulationData?.timelines) return new Set<string>()
    return new Set(simulationData.timelines.map((t) => t.asset))
  }, [simulationData])

  const scenarioAssetIds = useMemo(
    () => new Set(scenarios.map((s) => s.entry_point)),
    [scenarios],
  )

  const handleResult = (data: unknown) => {
    setResult(data as AgentResponse)
    setSelectedNode(null)
    setScenarios([])
    setNotification(null)
    setBeforeAfter(null)
    fetchTwinMemory()
    fetchRoadmap()
  }

  const handleNodeSelect = (data: AssetNodeData) => {
    setSelectedNode(data)
  }

  const handleCloseInspector = () => {
    setSelectedNode(null)
  }

  const handleCreateScenario = useCallback(
    (scenario: Scenario) => {
      setScenarios((prev) => [...prev, scenario])
    },
    [],
  )

  const handleRemoveScenario = useCallback((id: string) => {
    setScenarios((prev) => prev.filter((s) => s.id !== id))
  }, [])

  const handleRunScenarios = useCallback(async () => {
    setNotification(null)
    setIsRunning(true)

    const prevEntryPoint = result?.world_state?.entry_point ?? ""
    const prevRisk = result?.evaluation ?? ""

    try {
      const res = await fetch("http://localhost:8000/simulate-scenarios", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mission: result?.mission ?? "Baseline Analysis",
          world_state: result?.world_state ?? {},
          scenarios,
        }),
      })

      if (!res.ok) {
        const text = await res.text()
        throw new Error(text || `Server error: ${res.status}`)
      }

      const data = await res.json()
      const first = data.results?.[0]

      if (first) {
        setBeforeAfter({ entryPoint: prevEntryPoint, risk: prevRisk })
        setScenarios((prev) => prev.map((s) => ({ ...s, status: "completed" } as Scenario)))
        setResult((prev) => {
          if (!prev) return prev
          return {
            ...prev,
            evaluation: first.evaluation?.overall_risk ?? prev.evaluation,
            recommendation: first.recommendation ?? prev.recommendation,
            confidence: first.confidence ?? prev.confidence,
            world_state: first.updated_world_state ?? prev.world_state,
          }
        })
      }

      setNotification({ type: "success", message: "Simulation completed successfully." })
      setTimeout(() => setNotification(null), 4000)
      fetchTwinMemory()
      fetchRoadmap()
    } catch (err) {
      setNotification({
        type: "error",
        message: err instanceof Error ? err.message : "Simulation failed.",
      })
    } finally {
      setIsRunning(false)
    }
  }, [result, scenarios])

  return (
    <main className="min-h-screen p-4 md:p-8 max-w-7xl mx-auto space-y-8">
      <h1 className="text-3xl font-bold">Cyber Resilience Digital Twin Agent</h1>

      <MissionForm onResult={handleResult} />

      {result && (
        <>
          <ResultCard result={result} />

          {simulationData && evaluationData && (
            <SimulationResults
              attackType={scenarioMetadata?.scenario_name ?? "No data available"}
              entryPoint={entryPoint ?? "No data available"}
              target={target}
              attackPaths={attackPaths}
              simulation={simulationData}
              evaluation={evaluationData}
              recommendation={result.recommendation}
              beforeAfter={beforeAfter}
              twinMemory={twinMemory}
              roadmap={roadmap}
            />
          )}

          {assets.length > 0 && (
            <section>
              <h2 className="text-lg font-semibold mb-3">Network Graph</h2>
              <div className="flex flex-col lg:flex-row gap-6">
                <div className="flex-1 min-w-0 space-y-6">
                  <NetworkGraph
                    assets={assets}
                    entryPoint={entryPoint}
                    target={target}
                    scenarioAssetIds={scenarioAssetIds}
                    attackPaths={attackPaths}
                    compromisedAssetIds={compromisedAssetIds}
                    onNodeSelect={handleNodeSelect}
                  />
                  <ScenarioQueue
                    scenarios={scenarios}
                    onRemove={handleRemoveScenario}
                    onRun={handleRunScenarios}
                    isRunning={isRunning}
                  />
                  <WhatIfPanel
                    assets={assets}
                    worldState={result.world_state ?? {}}
                    mission={result.mission}
                  />
                  {notification && (
                    <Alert variant={notification.type === "error" ? "destructive" : "default"}>
                      {notification.type === "error" ? (
                        <AlertCircle className="h-4 w-4" />
                      ) : (
                        <CheckCircle2 className="h-4 w-4" />
                      )}
                      <AlertTitle>{notification.type === "error" ? "Error" : "Success"}</AlertTitle>
                      <AlertDescription>{notification.message}</AlertDescription>
                    </Alert>
                  )}
                </div>
                {selectedNode && (
                  <NodeInspector
                    data={selectedNode}
                    onClose={handleCloseInspector}
                    onCreateScenario={handleCreateScenario}
                  />
                )}
              </div>
            </section>
          )}
        </>
      )}
    </main>
  )
}
