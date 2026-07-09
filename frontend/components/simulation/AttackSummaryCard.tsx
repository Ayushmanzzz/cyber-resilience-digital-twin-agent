"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

interface AttackSummaryCardProps {
  attackType: string | undefined
  entryPoint: string | undefined
  target: string | undefined
  overallRisk: string
  confidence: number
}

export function AttackSummaryCard({
  attackType,
  entryPoint,
  target,
  overallRisk,
  confidence,
}: AttackSummaryCardProps) {
  const riskColor =
    overallRisk === "HIGH"
      ? "text-red-600"
      : overallRisk === "MEDIUM"
        ? "text-amber-600"
        : "text-green-600"

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Attack Summary</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
          <div>
            <span className="text-muted-foreground text-xs">Attack Type</span>
            <p className="font-medium capitalize">
              {attackType && attackType !== "unknown" ? attackType.replace(/_/g, " ") : "Baseline Analysis"}
            </p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Entry Point</span>
            <p className="font-medium">{entryPoint || "Not Available"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Target</span>
            <p className="font-medium">{target || "Not Available"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Overall Risk</span>
            <p className={`font-semibold ${riskColor}`}>{overallRisk}</p>
          </div>
          <div className="col-span-2">
            <span className="text-muted-foreground text-xs">Confidence</span>
            <p className="font-medium">{(confidence * 100).toFixed(0)}%</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
