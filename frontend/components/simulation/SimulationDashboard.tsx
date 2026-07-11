"use client"

import { ExecutiveSummaryCard } from "./ExecutiveSummaryCard"
import { AttackSummaryCard } from "./AttackSummaryCard"
import { AttackPathCard } from "./AttackPathCard"
import { TimelineCard } from "./TimelineCard"
import { ImpactCard } from "./ImpactCard"
import { ContainmentCard } from "./ContainmentCard"
import { ComparisonCard } from "./ComparisonCard"
import { TwinIntelligenceCard } from "./TwinIntelligenceCard"
import { RootCauseCard } from "./RootCauseCard"
import type { RootCauseAnalysis } from "./RootCauseCard"
import { PredictiveRiskCard } from "./PredictiveRiskCard"
import type { PredictiveRiskAnalysis } from "./PredictiveRiskCard"
import { ExperimentPlannerCard } from "./ExperimentPlannerCard"
import type { ExperimentRecommendation } from "./ExperimentPlannerCard"
import { TwinIntelligenceInsightsCard } from "./TwinIntelligenceInsightsCard"
import type { TwinInsight } from "./TwinIntelligenceInsightsCard"
import type { TwinMemorySummary } from "@/lib/types"
import { SecurityRoadmapCard } from "./SecurityRoadmapCard"
import type { RoadmapResponse } from "@/lib/types"
import type { SimulationShape, EvaluationShape, BeforeAfterShape } from "@/lib/types"

interface SimulationDashboardProps {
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

export function SimulationDashboard({
  attackType,
  entryPoint,
  target,
  attackPaths,
  simulation,
  evaluation,
  recommendation,
  beforeAfter,
  twinMemory,
  roadmap,
  rootCauseAnalysis,
  predictiveRisk,
  experimentRecommendations,
  twinIntelligence,
}: SimulationDashboardProps) {
  return (
    <div className="space-y-6">
      <TwinIntelligenceCard memory={twinMemory} />
      <SecurityRoadmapCard roadmap={roadmap} />

      <ExecutiveSummaryCard
        attackType={attackType}
        entryPoint={entryPoint}
        target={target}
        totalAssetsImpacted={simulation.total_assets_impacted}
        maximumAttackDepth={simulation.maximum_attack_depth}
        attackPathCount={attackPaths.length}
        bestStrategy={evaluation.best_strategy?.name ?? null}
      />

      <AttackSummaryCard
        attackType={attackType}
        entryPoint={entryPoint}
        target={target}
        overallRisk={evaluation.overall_risk}
        confidence={evaluation.confidence}
      />

      <RootCauseCard analysis={rootCauseAnalysis} />

      <PredictiveRiskCard analysis={predictiveRisk} />

      <ExperimentPlannerCard recommendations={experimentRecommendations} />

      <TwinIntelligenceInsightsCard insights={twinIntelligence} />

      <AttackPathCard attackPaths={attackPaths} />

      <TimelineCard timelines={simulation.timelines} />

      <ImpactCard
        totalAssetsImpacted={simulation.total_assets_impacted}
        criticalAssetsImpacted={simulation.critical_assets_impacted}
        maximumAttackDepth={simulation.maximum_attack_depth}
        attackPathCount={attackPaths.length}
      />

      <ContainmentCard
        bestStrategy={evaluation.best_strategy}
        recommendation={recommendation}
      />

      <ComparisonCard
        beforeAfter={beforeAfter}
        recommendedStrategy={evaluation.best_strategy}
      />
    </div>
  )
}
