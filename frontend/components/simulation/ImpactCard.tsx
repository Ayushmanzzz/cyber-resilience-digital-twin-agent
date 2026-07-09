"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

interface ImpactCardProps {
  totalAssetsImpacted: number
  criticalAssetsImpacted: number
  maximumAttackDepth: number
  attackPathCount: number
}

export function ImpactCard({
  totalAssetsImpacted,
  criticalAssetsImpacted,
  maximumAttackDepth,
  attackPathCount,
}: ImpactCardProps) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Impact Analysis</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
          <div>
            <span className="text-muted-foreground text-xs">Assets Impacted</span>
            <p className="font-medium text-lg">{totalAssetsImpacted}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Critical Assets Impacted</span>
            <p className="font-medium text-lg">{criticalAssetsImpacted}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Maximum Depth</span>
            <p className="font-medium text-lg">{maximumAttackDepth} hops</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Attack Paths</span>
            <p className="font-medium text-lg">{attackPathCount}</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
