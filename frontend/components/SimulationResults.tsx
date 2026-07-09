"use client"

import { SimulationDashboard } from "./simulation/SimulationDashboard"
import type { TwinMemorySummary } from "./simulation/TwinIntelligenceCard"
import type { RoadmapResponse } from "./simulation/SecurityRoadmapCard"

interface TimelineEntry {
  time: number
  asset: string
  status: string
}

interface SimulationShape {
  timelines: TimelineEntry[]
  total_assets_impacted: number
  maximum_attack_depth: number
  critical_assets_impacted: number
}

interface EvaluationShape {
  overall_risk: string
  confidence: number
  best_strategy: {
    name: string
    estimated_assets_saved: number
    new_attack_depth: number
    estimated_downtime: string
  } | null
}

interface BeforeAfterShape {
  entryPoint: string
  risk: string
}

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
