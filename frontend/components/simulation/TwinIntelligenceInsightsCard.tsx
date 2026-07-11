"use client"

import { useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

export interface TwinInsight {
  id: string
  category: string
  title: string
  description: string
  severity: string
  confidence: number
  supporting_evidence: string
  recommendation: string
}

interface TwinIntelligenceInsightsCardProps {
  insights: TwinInsight[] | null
}

const severityColor: Record<string, string> = {
  HIGH: "text-red-600 bg-red-50",
  MEDIUM: "text-amber-600 bg-amber-50",
  LOW: "text-green-600 bg-green-50",
}

const categoryColor: Record<string, string> = {
  ATTACK_PATTERN: "text-purple-600 bg-purple-50",
  CRITICAL_ASSET: "text-red-600 bg-red-50",
  ENTRY_POINT: "text-blue-600 bg-blue-50",
  MITIGATION: "text-green-600 bg-green-50",
  ATTACK_MODEL: "text-orange-600 bg-orange-50",
  COVERAGE: "text-gray-600 bg-gray-50",
}

const COLLAPSE_THRESHOLD = 5

export function TwinIntelligenceInsightsCard({ insights }: TwinIntelligenceInsightsCardProps) {
  const [expanded, setExpanded] = useState(false)

  if (!insights || insights.length === 0) {
    return (
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Twin Intelligence Insights</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No insights discovered yet. Insights appear as Twin Memory accumulates.</p>
        </CardContent>
      </Card>
    )
  }

  const shouldCollapse = insights.length > COLLAPSE_THRESHOLD
  const visibleInsights = shouldCollapse && !expanded ? insights.slice(0, COLLAPSE_THRESHOLD) : insights

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Twin Intelligence Insights</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {visibleInsights.map((insight) => (
          <div
            key={insight.id}
            className="border rounded-lg p-3 space-y-2"
          >
            <div className="flex items-center gap-2 flex-wrap">
              <span
                className={`text-xs font-bold px-2 py-0.5 rounded ${categoryColor[insight.category] || "text-gray-600 bg-gray-50"}`}
              >
                {insight.category.replace(/_/g, " ")}
              </span>
              <span
                className={`text-xs font-bold px-2 py-0.5 rounded ${severityColor[insight.severity] || "text-gray-600 bg-gray-50"}`}
              >
                {insight.severity}
              </span>
              <span className="font-medium text-sm">{insight.title}</span>
            </div>

            <p className="text-sm text-muted-foreground">{insight.description}</p>

            <div className="grid grid-cols-2 gap-x-6 gap-y-1 text-xs">
              <div>
                <span className="text-muted-foreground">Confidence: </span>
                <span className="font-medium">{(insight.confidence * 100).toFixed(0)}%</span>
              </div>
            </div>

            {insight.supporting_evidence && (
              <div className="text-xs">
                <span className="text-muted-foreground">Supporting Evidence: </span>
                <span>{insight.supporting_evidence}</span>
              </div>
            )}

            {insight.recommendation && (
              <div className="text-xs">
                <span className="text-muted-foreground">Recommendation: </span>
                <span className="font-medium">{insight.recommendation}</span>
              </div>
            )}
          </div>
        ))}

        {shouldCollapse && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-sm text-primary hover:underline w-full text-center py-1"
          >
            {expanded
              ? "Show less"
              : `Show ${insights.length - COLLAPSE_THRESHOLD} more insight${insights.length - COLLAPSE_THRESHOLD > 1 ? "s" : ""}`}
          </button>
        )}
      </CardContent>
    </Card>
  )
}
