"use client"

import { X, Play, Swords } from "lucide-react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { type Scenario } from "@/lib/types"
import { LoadingSpinner } from "@/components/LoadingSpinner"

interface ScenarioQueueProps {
  scenarios: Scenario[]
  onRemove: (id: string) => void
  onRun: () => void
  isRunning: boolean
}

export function ScenarioQueue({ scenarios, onRemove, onRun, isRunning }: ScenarioQueueProps) {
  if (scenarios.length === 0) return null

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm flex items-center gap-2">
          <Swords className="h-4 w-4" />
          Scenario Queue ({scenarios.length})
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <ul className="space-y-1.5">
          {scenarios.map((s) => (
            <li key={s.id} className="text-sm bg-muted rounded px-3 py-2">
              <div className="flex items-center justify-between">
                <span className="font-medium truncate">{s.name || "Unnamed Scenario"}</span>
                <button
                  onClick={() => onRemove(s.id)}
                  className="text-muted-foreground hover:text-destructive transition-colors shrink-0 ml-2"
                  aria-label={`Remove ${s.name}`}
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </div>
              <div className="text-xs text-muted-foreground mt-0.5">
                {s.entry_point}
                {s.steps.length > 0 && <> &middot; {s.steps.length} step{s.steps.length !== 1 ? "s" : ""}</>}
              </div>
              {s.goal && (
                <div className="text-xs text-muted-foreground truncate mt-0.5">
                  {s.goal}
                </div>
              )}
              {s.status !== "pending" && (
                <div className="mt-1">
                  <span className="text-[10px] font-medium text-green-700 bg-green-100 px-1.5 py-0.5 rounded">
                    Completed
                  </span>
                </div>
              )}
            </li>
          ))}
        </ul>

        <Button variant="default" size="sm" className="w-full gap-1.5" onClick={onRun} disabled={isRunning}>
          {isRunning ? (
            <LoadingSpinner />
          ) : (
            <Play className="h-3.5 w-3.5" />
          )}
          {isRunning ? "Simulating..." : "Run Scenarios"}
        </Button>
      </CardContent>
    </Card>
  )
}
