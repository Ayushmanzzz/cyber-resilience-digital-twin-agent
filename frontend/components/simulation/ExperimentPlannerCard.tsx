"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

export interface ExperimentRecommendation {
  title: string
  description: string
  priority: string
  reason: string
  recommended_attack_model: string
  recommended_entry_point: string
  expected_learning: string
  estimated_risk: string
}

interface ExperimentPlannerCardProps {
  recommendations: ExperimentRecommendation[] | null
}

const priorityColor: Record<string, string> = {
  HIGH: "text-red-600 bg-red-50",
  MEDIUM: "text-amber-600 bg-amber-50",
  LOW: "text-green-600 bg-green-50",
}

const riskColor: Record<string, string> = {
  HIGH: "text-red-600 bg-red-50",
  MEDIUM: "text-amber-600 bg-amber-50",
  LOW: "text-green-600 bg-green-50",
}

export function ExperimentPlannerCard({ recommendations }: ExperimentPlannerCardProps) {
  if (!recommendations || recommendations.length === 0) {
    return (
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Experiment Planner</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No experiment recommendations available.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Experiment Planner</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {recommendations.map((rec, idx) => (
          <div
            key={idx}
            className="border rounded-lg p-3 space-y-2"
          >
            <div className="flex items-center gap-2">
              <span
                className={`text-xs font-bold px-2 py-0.5 rounded ${priorityColor[rec.priority] || "text-gray-600 bg-gray-50"}`}
              >
                {rec.priority}
              </span>
              <span className="font-medium text-sm">{rec.title}</span>
            </div>

            <p className="text-sm text-muted-foreground">{rec.description}</p>

            <div className="grid grid-cols-2 gap-x-6 gap-y-1 text-xs">
              {rec.recommended_attack_model && (
                <div>
                  <span className="text-muted-foreground">Attack Model: </span>
                  <span className="font-medium capitalize">
                    {rec.recommended_attack_model.replace(/_/g, " ")}
                  </span>
                </div>
              )}
              {rec.recommended_entry_point && (
                <div>
                  <span className="text-muted-foreground">Entry Point: </span>
                  <span className="font-medium">{rec.recommended_entry_point}</span>
                </div>
              )}
              <div>
                <span className="text-muted-foreground">Estimated Risk: </span>
                <span className={`font-medium ${riskColor[rec.estimated_risk] || "text-gray-600"}`}>
                  {rec.estimated_risk}
                </span>
              </div>
            </div>

            {rec.expected_learning && (
              <div className="text-xs">
                <span className="text-muted-foreground">Expected Learning: </span>
                <span>{rec.expected_learning}</span>
              </div>
            )}

            {rec.reason && (
              <div className="text-xs text-muted-foreground">
                <span className="text-muted-foreground">Reason: </span>
                <span>{rec.reason}</span>
              </div>
            )}
          </div>
        ))}
      </CardContent>
    </Card>
  )
}
