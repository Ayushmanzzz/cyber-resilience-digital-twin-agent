"use client"

import { ArrowDown } from "lucide-react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import type { Strategy, BeforeAfterShape } from "@/lib/types"

interface ComparisonCardProps {
  beforeAfter: BeforeAfterShape | null
  recommendedStrategy: Strategy | null
}

export function ComparisonCard({ beforeAfter, recommendedStrategy }: ComparisonCardProps) {
  if (!beforeAfter) return null

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Before vs After</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          <div className="text-center">
            <span className="text-muted-foreground text-xs">Current Risk</span>
            <p className="font-semibold text-lg">
              {beforeAfter?.risk || "No data available"}
            </p>
          </div>

          <div className="flex justify-center">
            <ArrowDown className="h-5 w-5 text-muted-foreground" />
          </div>

          <div className="text-center">
            <span className="text-muted-foreground text-xs">Recommended Strategy</span>
            <p className="font-medium">{recommendedStrategy?.name || "No data available"}</p>
          </div>

          <div className="flex justify-center">
            <ArrowDown className="h-5 w-5 text-muted-foreground" />
          </div>

          <div className="text-center">
            <span className="text-muted-foreground text-xs">Expected Improvement</span>
            {recommendedStrategy ? (
              <div className="space-y-1">
                <p className="font-medium text-green-600">
                  {recommendedStrategy.estimated_assets_saved} assets saved
                </p>
                <p className="text-xs text-muted-foreground">
                  Attack depth reduced to {recommendedStrategy.new_attack_depth}
                </p>
              </div>
            ) : (
              <p className="font-medium">No data available</p>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
