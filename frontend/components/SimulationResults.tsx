"use client"

import { SimulationDashboard } from "./simulation/SimulationDashboard"
import type { RootCauseAnalysis } from "./simulation/RootCauseCard"
import type { PredictiveRiskAnalysis } from "./simulation/PredictiveRiskCard"
import type { ExperimentRecommendation } from "./simulation/ExperimentPlannerCard"
import type { TwinInsight } from "./simulation/TwinIntelligenceInsightsCard"
import type { TwinMemorySummary } from "./simulation/TwinIntelligenceCard"
import type { RoadmapResponse } from "./simulation/SecurityRoadmapCard"
import type { SimulationShape, EvaluationShape, BeforeAfterShape } from "@/lib/types"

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
  rootCauseAnalysis: RootCauseAnalysis | null
  predictiveRisk: PredictiveRiskAnalysis | null
  experimentRecommendations: ExperimentRecommendation[] | null
  twinIntelligence: TwinInsight[] | null
}

export function SimulationResults(props: SimulationResultsProps) {
  return <SimulationDashboard {...props} />
}
