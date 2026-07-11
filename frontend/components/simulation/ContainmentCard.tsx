"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import type { Strategy } from "@/lib/types"

interface ContainmentCardProps {
  bestStrategy: Strategy | null
  recommendation: string
}

export function ContainmentCard({ bestStrategy, recommendation }: ContainmentCardProps) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Containment Recommendation</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {bestStrategy ? (
          <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
            <div className="col-span-2">
              <span className="text-muted-foreground text-xs">Best Strategy</span>
              <p className="font-medium">{bestStrategy.name}</p>
            </div>
            <div>
              <span className="text-muted-foreground text-xs">Estimated Assets Saved</span>
              <p className="font-medium">{bestStrategy.estimated_assets_saved}</p>
            </div>
            <div>
              <span className="text-muted-foreground text-xs">New Depth</span>
              <p className="font-medium">{bestStrategy.new_attack_depth}</p>
            </div>
            <div>
              <span className="text-muted-foreground text-xs">Downtime</span>
              <p className="font-medium">{bestStrategy.estimated_downtime}</p>
            </div>
          </div>
        ) : (
          <p className="text-sm text-muted-foreground">No data available</p>
        )}
        <hr className="border-muted" />
        <div>
          <span className="text-muted-foreground text-xs">Full Recommendation</span>
          <p className="text-sm mt-1 whitespace-pre-line">{recommendation}</p>
        </div>
      </CardContent>
    </Card>
  )
}
