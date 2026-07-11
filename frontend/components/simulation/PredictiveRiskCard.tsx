"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

export interface PredictiveRiskAnalysis {
  highest_risk_asset: string
  predicted_next_target: string
  predicted_attack_path: string
  predicted_attack_depth: number
  predicted_network_risk: string
  confidence: number
  reasoning: string
  top_risk_assets: Array<{ asset: string; risk_score: number }>
}

interface PredictiveRiskCardProps {
  analysis: PredictiveRiskAnalysis | null
}

const riskColor: Record<string, string> = {
  HIGH: "text-red-600 bg-red-50",
  MEDIUM: "text-amber-600 bg-amber-50",
  LOW: "text-green-600 bg-green-50",
}

export function PredictiveRiskCard({ analysis }: PredictiveRiskCardProps) {
  if (!analysis) {
    return (
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-sm">Predictive Risk Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground">No predictive risk analysis available.</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Predictive Risk Analysis</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
          <div>
            <span className="text-muted-foreground text-xs">Highest Risk Asset</span>
            <p className="font-medium">{analysis.highest_risk_asset || "No data available"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Predicted Next Target</span>
            <p className="font-medium">{analysis.predicted_next_target || "No prediction available"}</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Predicted Attack Depth</span>
            <p className="font-medium">{analysis.predicted_attack_depth} hops</p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Predicted Network Risk</span>
            <p className={`font-medium px-2 py-0.5 rounded inline-block ${riskColor[analysis.predicted_network_risk] || "text-gray-600 bg-gray-50"}`}>
              {analysis.predicted_network_risk}
            </p>
          </div>
          <div>
            <span className="text-muted-foreground text-xs">Confidence</span>
            <p className="font-medium">{(analysis.confidence * 100).toFixed(0)}%</p>
          </div>
        </div>

        {analysis.predicted_attack_path && (
          <div>
            <span className="text-muted-foreground text-xs">Predicted Attack Path</span>
            <p className="font-medium text-sm mt-1">{analysis.predicted_attack_path}</p>
          </div>
        )}

        {analysis.top_risk_assets.length > 0 && (
          <div>
            <span className="text-muted-foreground text-xs">Top Risk Assets</span>
            <div className="mt-2 space-y-2">
              {analysis.top_risk_assets.map((item, idx) => (
                <div key={idx} className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2">
                    <span className="bg-primary text-primary-foreground text-xs font-bold w-5 h-5 rounded-full flex items-center justify-center shrink-0">
                      {idx + 1}
                    </span>
                    {item.asset}
                  </span>
                  <span className="text-muted-foreground font-mono text-xs">
                    {item.risk_score.toFixed(2)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {analysis.reasoning && (
          <div className="border-t pt-3">
            <span className="text-muted-foreground text-xs">Reasoning</span>
            <p className="text-sm mt-1 leading-relaxed">{analysis.reasoning}</p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
