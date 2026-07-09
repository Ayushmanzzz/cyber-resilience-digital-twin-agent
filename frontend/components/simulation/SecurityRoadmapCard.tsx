"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export interface RoadmapItem {
  priority: number
  title: string
  reason: string
  expected_risk_reduction: string
  implementation_effort: string
  confidence: number
  supporting_evidence: string
}

export interface RoadmapResponse {
  overall_goal: string
  current_risk: string
  projected_risk: string
  roadmap: RoadmapItem[]
  summary: string
}

interface SecurityRoadmapCardProps {
  roadmap: RoadmapResponse | null
}

const effortColors: Record<string, string> = {
  Low: "text-green-600",
  Medium: "text-yellow-600",
  High: "text-red-600",
}

export function SecurityRoadmapCard({ roadmap }: SecurityRoadmapCardProps) {
  if (!roadmap || roadmap.roadmap.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Security Roadmap</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">
            {roadmap?.summary || "No simulation data available. Run simulations to generate a security roadmap."}
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Security Roadmap</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-3 gap-4 text-sm">
          <div>
            <span className="text-muted-foreground text-xs">Overall Goal</span>
            <p className="font-medium text-xs mt-0.5">{roadmap.overall_goal}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Current Risk</span>
            <p className="font-semibold mt-0.5">{roadmap.current_risk}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Projected Risk</span>
            <p className="font-semibold mt-0.5">{roadmap.projected_risk}</p>
          </div>
        </div>

        <hr className="border-muted" />

        <div className="space-y-3">
          {roadmap.roadmap.map((item) => (
            <div key={item.priority} className="border rounded-lg p-3 text-sm">
              <div className="flex items-start justify-between mb-1">
                <div className="flex items-center gap-2">
                  <span className="bg-primary text-primary-foreground text-xs font-bold w-5 h-5 rounded-full flex items-center justify-center shrink-0">
                    {item.priority}
                  </span>
                  <span className="font-semibold">{item.title}</span>
                </div>
                <span className={`text-xs font-medium shrink-0 ml-2 ${effortColors[item.implementation_effort] || ""}`}>
                  {item.implementation_effort} effort
                </span>
              </div>
              <p className="text-muted-foreground text-xs mt-1">{item.reason}</p>
              <div className="grid grid-cols-2 gap-x-4 gap-y-1 mt-2 text-xs">
                <div>
                  <span className="text-muted-foreground">Expected reduction:</span>
                  <p className="font-medium">{item.expected_risk_reduction}</p>
                </div>
                <div>
                  <span className="text-muted-foreground">Confidence:</span>
                  <p className="font-medium">{(item.confidence * 100).toFixed(0)}%</p>
                </div>
              </div>
              {item.supporting_evidence && (
                <p className="text-muted-foreground text-xs mt-1 italic">
                  {item.supporting_evidence}
                </p>
              )}
            </div>
          ))}
        </div>

        <p className="text-xs text-muted-foreground">{roadmap.summary}</p>
      </CardContent>
    </Card>
  )
}
