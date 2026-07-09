"use client"

import { useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Loader2, ArrowDown, ShieldCheck } from "lucide-react"

type ChangeType = "enable_mfa" | "disable_asset" | "block_connection" | "isolate_asset"

const CHANGE_LABELS: Record<ChangeType, string> = {
  enable_mfa: "Enable MFA",
  disable_asset: "Disable Asset",
  block_connection: "Block Connection",
  isolate_asset: "Mark Asset as Isolated",
}

const CHANGE_DESCRIPTIONS: Record<ChangeType, string> = {
  enable_mfa: "Adds multi-factor authentication to all systems",
  disable_asset: "Removes the selected asset from the network",
  block_connection: "Blocks communication between two assets",
  isolate_asset: "Disconnects the selected asset from all peers",
}

interface Asset {
  id: string
  type?: string
  critical?: boolean
  connected_to?: string[]
}

interface ComparisonMetrics {
  risk_before: string
  risk_after: string
  assets_impacted_before: number
  assets_impacted_after: number
  maximum_depth_before: number
  maximum_depth_after: number
  critical_assets_saved: number
  recommended_strategy: string | null
}

interface CounterfactualResponse {
  baseline: Record<string, unknown>
  counterfactual: Record<string, unknown>
  comparison: ComparisonMetrics
}

interface WhatIfPanelProps {
  assets: Asset[]
  worldState: Record<string, unknown>
  mission: string
}

function MetricRow({ label, before, after, good }: { label: string; before: string | number; after: string | number; good: "lower" | "higher" }) {
  const improved =
    good === "lower"
      ? Number(after) < Number(before)
      : good === "higher"
        ? Number(after) > Number(before)
        : false

  return (
    <div className="flex items-center justify-between py-1.5 text-sm">
      <span className="text-muted-foreground">{label}</span>
      <div className="flex items-center gap-2">
        <span className="font-medium">{String(before)}</span>
        <ArrowDown className="h-3 w-3 text-muted-foreground" />
        <span className={`font-medium ${improved ? "text-green-600" : "text-red-600"}`}>
          {String(after)}
        </span>
      </div>
    </div>
  )
}

export function WhatIfPanel({ assets, worldState, mission }: WhatIfPanelProps) {
  const [changeType, setChangeType] = useState<ChangeType>("enable_mfa")
  const [targetAsset, setTargetAsset] = useState("")
  const [sourceAsset, setSourceAsset] = useState("")
  const [targetConnection, setTargetConnection] = useState("")
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<CounterfactualResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const needsTarget = changeType === "disable_asset" || changeType === "isolate_asset"
  const needsSource = changeType === "block_connection"

  const selectedSourceConnections = sourceAsset
    ? assets.find((a) => a.id === sourceAsset)?.connected_to ?? []
    : []

  const connectedOptions = selectedSourceConnections.filter((id) =>
    assets.some((a) => a.id === id),
  )

  const handleRun = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    const payload: Record<string, unknown> = {
      mission,
      world_state: worldState,
      change: {
        change_type: changeType,
        target_asset: targetAsset,
        source_asset: sourceAsset,
        target_connection: targetConnection,
      },
    }

    try {
      const res = await fetch("http://localhost:8000/compare-scenarios", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })

      if (!res.ok) {
        const text = await res.text()
        throw new Error(text || `Server error: ${res.status}`)
      }

      const data: CounterfactualResponse = await res.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm flex items-center gap-2">
          <ShieldCheck className="h-4 w-4" />
          What If Analysis
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <label className="text-xs text-muted-foreground font-medium">Change Type</label>
          <div className="grid grid-cols-2 gap-2">
            {(Object.entries(CHANGE_LABELS) as [ChangeType, string][]).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => {
                  setChangeType(key)
                  if (key === "enable_mfa") {
                    setTargetAsset("")
                    setSourceAsset("")
                    setTargetConnection("")
                  }
                }}
                className={`text-left px-3 py-2 rounded-md border text-xs transition-colors ${
                  changeType === key
                    ? "border-primary bg-primary/5 text-primary font-medium"
                    : "border-border hover:border-muted-foreground"
                }`}
              >
                <div className="font-medium">{label}</div>
                <div className="text-[10px] text-muted-foreground mt-0.5 leading-tight">
                  {CHANGE_DESCRIPTIONS[key]}
                </div>
              </button>
            ))}
          </div>
        </div>

        {needsTarget && (
          <div className="space-y-1.5">
            <label className="text-xs text-muted-foreground font-medium">Target Asset</label>
            <select
              value={targetAsset}
              onChange={(e) => setTargetAsset(e.target.value)}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-xs"
            >
              <option value="">Select asset...</option>
              {assets.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.id} {a.critical ? "(critical)" : ""}
                </option>
              ))}
            </select>
          </div>
        )}

        {needsSource && (
          <>
            <div className="space-y-1.5">
              <label className="text-xs text-muted-foreground font-medium">Source Asset</label>
              <select
                value={sourceAsset}
                onChange={(e) => {
                  setSourceAsset(e.target.value)
                  setTargetConnection("")
                }}
                className="w-full rounded-md border border-border bg-background px-3 py-2 text-xs"
              >
                <option value="">Select source...</option>
                {assets.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.id}
                  </option>
                ))}
              </select>
            </div>
            {sourceAsset && (
              <div className="space-y-1.5">
                <label className="text-xs text-muted-foreground font-medium">Target Connection</label>
                <select
                  value={targetConnection}
                  onChange={(e) => setTargetConnection(e.target.value)}
                  className="w-full rounded-md border border-border bg-background px-3 py-2 text-xs"
                >
                  <option value="">Select connection...</option>
                  {connectedOptions.map((id) => (
                    <option key={id} value={id}>
                      {id}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </>
        )}

        <Button
          onClick={handleRun}
          disabled={loading || (needsTarget && !targetAsset) || (needsSource && (!sourceAsset || !targetConnection))}
          className="w-full"
          size="sm"
        >
          {loading ? (
            <>
              <Loader2 className="mr-2 h-3 w-3 animate-spin" />
              Running...
            </>
          ) : (
            "Run Comparison"
          )}
        </Button>

        {error && (
          <div className="text-xs text-red-600 bg-red-50 dark:bg-red-950 rounded-md px-3 py-2">{error}</div>
        )}

        {result && (
          <div className="border rounded-md divide-y">
            <div className="px-3 py-2 bg-muted/30">
              <span className="text-xs font-medium">Baseline vs Modified</span>
            </div>

            <MetricRow
              label="Risk Level"
              before={result.comparison.risk_before}
              after={result.comparison.risk_after}
              good="lower"
            />
            <MetricRow
              label="Assets Impacted"
              before={result.comparison.assets_impacted_before}
              after={result.comparison.assets_impacted_after}
              good="lower"
            />
            <MetricRow
              label="Max Attack Depth"
              before={result.comparison.maximum_depth_before}
              after={result.comparison.maximum_depth_after}
              good="lower"
            />
            <MetricRow
              label="Critical Assets Saved"
              before={result.comparison.critical_assets_saved}
              after={result.comparison.critical_assets_saved}
              good="higher"
            />

            {result.comparison.recommended_strategy && (
              <div className="px-3 py-2 flex items-center justify-between text-sm">
                <span className="text-muted-foreground">Recommended Strategy</span>
                <span className="font-medium text-green-600">
                  {result.comparison.recommended_strategy}
                </span>
              </div>
            )}
          </div>
        )}

        <details className="text-[10px] text-muted-foreground">
          <summary className="cursor-pointer">How it works</summary>
          <p className="mt-1 leading-relaxed">
            The current world state is cloned, one change is applied, and the full agent pipeline runs
            on both the original and modified states. Results are compared to estimate the impact of the change.
          </p>
        </details>
      </CardContent>
    </Card>
  )
}
