"use client"

import { useState } from "react"
import { X, Server, ShieldAlert, Network, ArrowRight, Swords } from "lucide-react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { ScenarioBuilder } from "@/components/ScenarioBuilder"
import { type AssetNodeData } from "./AssetNode"
import { type Scenario } from "@/lib/types"

interface NodeInspectorProps {
  data: AssetNodeData | null
  onClose: () => void
  onCreateScenario: (scenario: Scenario) => void
}

export function NodeInspector({ data, onClose, onCreateScenario }: NodeInspectorProps) {
  const [showBuilder, setShowBuilder] = useState(false)
  if (!data) return null

  if (showBuilder) {
    return (
      <Card className="w-72 shrink-0">
        <CardHeader className="flex flex-row items-center justify-between pb-2">
          <CardTitle className="text-sm">New Scenario</CardTitle>
          <button onClick={onClose} className="text-muted-foreground hover:text-foreground transition-colors">
            <X className="h-4 w-4" />
          </button>
        </CardHeader>
        <CardContent>
          <ScenarioBuilder
            entryPoint={data.label}
            onCancel={() => setShowBuilder(false)}
            onCreate={(scenario) => {
              onCreateScenario(scenario)
              setShowBuilder(false)
            }}
          />
        </CardContent>
      </Card>
    )
  }

  return (
    <Card className="w-72 shrink-0">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <CardTitle className="text-sm">{data.label}</CardTitle>
        <button onClick={onClose} className="text-muted-foreground hover:text-foreground transition-colors">
          <X className="h-4 w-4" />
        </button>
      </CardHeader>
      <CardContent className="space-y-4 text-sm">
        <div className="flex items-center gap-2">
          <Server className="h-4 w-4 text-muted-foreground shrink-0" />
          <div>
            <span className="text-muted-foreground text-xs">Type</span>
            <p className="font-medium">{data.type}</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <ShieldAlert className="h-4 w-4 text-muted-foreground shrink-0" />
          <div>
            <span className="text-muted-foreground text-xs">Critical</span>
            <p className={data.critical ? "text-red-600 font-semibold" : "text-muted-foreground"}>
              {data.critical ? "Yes" : "No"}
            </p>
          </div>
        </div>

        {data.isEntryPoint && (
          <div className="flex items-center gap-2">
            <Network className="h-4 w-4 text-blue-500 shrink-0" />
            <span className="text-blue-700 font-medium">Entry Point</span>
          </div>
        )}

        {data.isTarget && (
          <div className="flex items-center gap-2">
            <Network className="h-4 w-4 text-amber-500 shrink-0" />
            <span className="text-amber-700 font-medium">Target</span>
          </div>
        )}

        <div>
          <span className="text-muted-foreground text-xs flex items-center gap-1 mb-1">
            <ArrowRight className="h-3 w-3" />
            Connections
          </span>
          {data.connections.length > 0 ? (
            <ul className="list-disc list-inside space-y-0.5">
              {data.connections.map((conn) => (
                <li key={conn} className="text-sm">{conn}</li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-muted-foreground italic">None</p>
          )}
        </div>

        <div className="border-t pt-3">
          <Button
            variant="outline"
            size="sm"
            className="w-full gap-1.5"
            onClick={() => setShowBuilder(true)}
          >
            <Swords className="h-3.5 w-3.5" />
            Create Scenario
          </Button>
        </div>
      </CardContent>
    </Card>
  )
}
