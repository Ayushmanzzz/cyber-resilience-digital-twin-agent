"use client"

import { useCallback } from "react"
import { MissionForm } from "@/components/MissionForm"
import { ResultCard } from "@/components/ResultCard"
import { NetworkGraph } from "@/components/NetworkGraph"
import { NodeInspector } from "@/components/NodeInspector"
import { ScenarioQueue } from "@/components/ScenarioQueue"
import { SimulationResults } from "@/components/SimulationResults"
import { WhatIfPanel } from "@/components/WhatIfPanel"
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert"
import { AlertCircle, CheckCircle2 } from "lucide-react"
import { useAgent } from "@/hooks/useAgent"
import { useSimulation } from "@/hooks/useSimulation"
import { useTwinMemory } from "@/hooks/useTwinMemory"
import { useRoadmap } from "@/hooks/useRoadmap"
import { useNetworkGraph } from "@/hooks/useNetworkGraph"

export default function Home() {
  const {
    result,
    loading: agentLoading,
    error: agentError,
    setResult,
    worldState,
    assets,
    entryPoint,
    target,
  } = useAgent()

  const { twinMemory, refreshMemory } = useTwinMemory()
  const { roadmap, refreshRoadmap } = useRoadmap()

  const refreshData = useCallback(async () => {
    await Promise.all([refreshMemory(), refreshRoadmap()])
  }, [refreshMemory, refreshRoadmap])

  const {
    scenarios,
    isRunning,
    notification,
    beforeAfter,
    addScenario,
    removeScenario,
    runScenarios,
  } = useSimulation(result, setResult, refreshData)

  const {
    selectedNode,
    attackPaths,
    simulationData,
    evaluationData,
    scenarioMetadata,
    compromisedAssetIds,
    scenarioAssetIds,
    selectNode,
    clearSelectedNode,
  } = useNetworkGraph(result, scenarios)

  const handleResult = useCallback(
    (data: unknown) => {
      setResult(data as any)
      refreshData()
    },
    [setResult, refreshData],
  )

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
              rootCauseAnalysis={result.root_cause_analysis ?? null}
              predictiveRisk={result.predictive_risk ?? null}
              experimentRecommendations={result.experiment_recommendations ?? null}
              twinIntelligence={result.twin_intelligence ?? null}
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
                    onNodeSelect={selectNode}
                  />
                  <ScenarioQueue
                    scenarios={scenarios}
                    onRemove={removeScenario}
                    onRun={runScenarios}
                    isRunning={isRunning}
                  />
                  <WhatIfPanel
                    assets={assets}
                    worldState={(result.world_state ?? {}) as Record<string, unknown>}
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
                    onClose={clearSelectedNode}
                    onCreateScenario={addScenario}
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
