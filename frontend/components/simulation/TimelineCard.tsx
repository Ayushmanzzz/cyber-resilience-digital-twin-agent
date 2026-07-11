"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import type { TimelineEntry } from "@/lib/types"

interface TimelineCardProps {
  timelines: TimelineEntry[]
}

export function TimelineCard({ timelines }: TimelineCardProps) {
  if (timelines.length === 0) return null

  const sorted = [...timelines].sort((a, b) => a.time - b.time)

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">Timeline</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {sorted.map((entry, idx) => (
            <div key={`${entry.time}-${entry.asset}-${idx}`} className="flex items-start gap-3">
              <div className="flex flex-col items-center">
                <div className="w-2.5 h-2.5 rounded-full bg-red-500 mt-1 shrink-0" />
                {idx < sorted.length - 1 && <div className="w-0.5 flex-1 min-h-0 bg-red-200" />}
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs text-muted-foreground">
                    T+{entry.time}
                  </span>
                  <span className="font-medium text-sm">{entry.asset}</span>
                </div>
                <p className="text-xs text-red-600 font-medium">{entry.status}</p>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
