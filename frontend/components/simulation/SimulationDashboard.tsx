"use client"

import { ExecutiveSummaryCard } from "./ExecutiveSummaryCard"
import { AttackSummaryCard } from "./AttackSummaryCard"
import { AttackPathCard } from "./AttackPathCard"
import { TimelineCard } from "./TimelineCard"
import { ImpactCard } from "./ImpactCard"
import { ContainmentCard } from "./ContainmentCard"
import { ComparisonCard } from "./ComparisonCard"
import { TwinIntelligenceCard, type TwinMemorySummary } from "./TwinIntelligenceCard"
import { SecurityRoadmapCard, type RoadmapResponse } from "./SecurityRoadmapCard"
import type { SimulationShape, EvaluationShape, BeforeAfterShape } from "./types"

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
