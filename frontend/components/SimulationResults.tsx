"use client"

import { SimulationDashboard } from "./simulation/SimulationDashboard"
import type { TwinMemorySummary } from "./simulation/TwinIntelligenceCard"
import type { RoadmapResponse } from "./simulation/SecurityRoadmapCard"
import type { SimulationShape, EvaluationShape, BeforeAfterShape } from "./simulation/types"

interface SimulationResultsProps {
  attackType: string
  entryPoint: string
  target: string | undefined
  attackPaths: string[][]
  simulation: SimulationShape
  evaluation: EvaluationShape
  recommendation: string
  beforeAfter: BeforeAfterShape | null
  twinMemory: TwinMemorySummary | null
  roadmap: RoadmapResponse | null
}

export function SimulationResults(props: SimulationResultsProps) {
  return <SimulationDashboard {...props} />
}
