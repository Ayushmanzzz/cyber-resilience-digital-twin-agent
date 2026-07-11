"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

export interface RootCauseAnalysis {
  attack_model: string
  entry_point: string
  target_asset: string
  primary_attack_path: string
  attack_depth: number
  assets_compromised: number
  critical_assets_compromised: number
  root_causes: string[]
  failed_controls: string[]
  recommended_priorities: string[]
  attack_summary: string
  narrative: string
}

interface RootCauseCardProps {
  analysis: RootCauseAnalysis | null
}

export function RootCauseCard({ analysis }: RootCauseCardProps) {
  if (!analysis) {
    return (
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Root Cause Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No root cause analysis available.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Root Cause Analysis</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
          <div>
            <span className="text-muted-foreground text-xs">Attack Model</span>
            <p className="font-medium capitalize">
              {analysis.attack_model ? analysis.attack_model.replace(/_/g, " ") : "No data available"}
            </p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Entry Point</span>
            <p className="font-medium">{analysis.entry_point || "No data available"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Target Asset</span>
            <p className="font-medium">{analysis.target_asset || "Not specified"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Attack Depth</span>
            <p className="font-medium">{analysis.attack_depth} hops</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Assets Compromised</span>
            <p className="font-medium">{analysis.assets_compromised}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Critical Assets Compromised</span>
            <p className="font-medium text-red-600">{analysis.critical_assets_compromised}</p>
          </div>
        </div>

        {analysis.primary_attack_path && (
          <div>
            <span className="text-muted-foreground text-xs">Primary Attack Path</span>
            <p className="font-medium text-sm mt-1">{analysis.primary_attack_path}</p>
          </div>
        )}

        {analysis.root_causes.length > 0 && (
          <div>
            <span className="text-muted-foreground text-xs">Root Causes</span>
            <ul className="mt-1 space-y-1">
              {analysis.root_causes.map((cause, idx) => (
                <li key={idx} className="text-sm flex items-start gap-2">
                  <span className="text-red-500 mt-0.5">•</span>
                  <span>{cause}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {analysis.failed_controls.length > 0 && (
          <div>
            <span className="text-muted-foreground text-xs">Failed Controls</span>
            <ul className="mt-1 space-y-1">
              {analysis.failed_controls.map((control, idx) => (
                <li key={idx} className="text-sm flex items-start gap-2">
                  <span className="text-amber-500 mt-0.5">•</span>
                  <span>{control}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {analysis.recommended_priorities.length > 0 && (
          <div>
            <span className="text-muted-foreground text-xs">Recommended Priorities</span>
            <ul className="mt-1 space-y-1">
              {analysis.recommended_priorities.map((priority, idx) => (
                <li key={idx} className="text-sm flex items-start gap-2">
                  <span className="bg-primary text-primary-foreground text-xs font-bold w-5 h-5 rounded-full flex items-center justify-center shrink-0">
                    {idx + 1}
                  </span>
                  <span>{priority}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {analysis.narrative && (
          <div className="border-t pt-3">
            <span className="text-muted-foreground text-xs">Narrative</span>
            <p className="text-sm mt-1 leading-relaxed">{analysis.narrative}</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
