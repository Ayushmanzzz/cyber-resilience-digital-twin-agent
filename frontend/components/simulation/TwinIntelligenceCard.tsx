"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export interface TwinMemorySummary {
  simulation_count: number
  top_attacked_assets: { asset: string; count: number }[]
  top_entry_points: { entry_point: string; count: number }[]
  most_common_attack_paths: { path: string; count: number }[]
  most_impacted_critical_assets: { asset: string; count: number }[]
  most_recommended_mitigations: { mitigation: string; count: number }[]
}

interface TwinIntelligenceCardProps {
  memory: TwinMemorySummary | null
}

export function TwinIntelligenceCard({ memory }: TwinIntelligenceCardProps) {
  if (!memory || memory.simulation_count === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Twin Intelligence</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No historical simulations available.</p>
        </CardContent>
      </Card>
    )
  }

  const topRiskAsset = memory.top_attacked_assets[0]?.asset ?? "No data available"
  const topEntryPoint = memory.top_entry_points[0]?.entry_point ?? "No data available"
  const topMitigation = memory.most_recommended_mitigations[0]?.mitigation ?? "No data available"
  const topAttackChain = memory.most_common_attack_paths[0]?.path ?? "No data available"
  const topCriticalAsset = memory.most_impacted_critical_assets[0]?.asset ?? "No data available"

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Twin Intelligence</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <span className="text-muted-foreground">Simulation Count</span>
            <p className="font-semibold">{memory.simulation_count}</p>
          </div>
          <div>
            <span className="text-muted-foreground">Top Risk Asset</span>
            <p className="font-semibold truncate" title={topRiskAsset}>{topRiskAsset}</p>
          </div>
          <div>
            <span className="text-muted-foreground">Top Entry Point</span>
            <p className="font-semibold truncate" title={topEntryPoint}>{topEntryPoint}</p>
          </div>
          <div>
            <span className="text-muted-foreground">Top Mitigation</span>
            <p className="font-semibold truncate" title={topMitigation}>{topMitigation}</p>
          </div>
          <div className="col-span-2">
            <span className="text-muted-foreground">Top Attack Chain</span>
            <p className="font-semibold truncate text-xs" title={topAttackChain}>{topAttackChain}</p>
          </div>
          <div className="col-span-2">
            <span className="text-muted-foreground">Most Frequently Impacted Critical Asset</span>
            <p className="font-semibold truncate" title={topCriticalAsset}>{topCriticalAsset}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
