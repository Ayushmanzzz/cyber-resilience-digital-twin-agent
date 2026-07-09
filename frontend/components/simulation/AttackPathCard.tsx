"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

interface AttackPathCardProps {
  attackPaths: string[][]
}

export function AttackPathCard({ attackPaths }: AttackPathCardProps) {
  if (attackPaths.length === 0) return null

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-sm">
          Attack Path{attackPaths.length > 1 ? "s" : ""}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {attackPaths.map((path, pathIdx) => (
            <div key={pathIdx}>
              {pathIdx > 0 && <hr className="mb-4 border-muted" />}
              <div className="space-y-1">
                {path.map((asset, assetIdx) => (
                  <div key={`${pathIdx}-${assetIdx}`} className="flex items-center gap-3">
                    <div className="flex flex-col items-center">
                      <div className="w-2 h-2 rounded-full bg-red-500 shrink-0" />
                      {assetIdx < path.length - 1 && (
                        <div className="w-0.5 h-5 bg-red-300" />
                      )}
                    </div>
                    <span className="text-sm font-medium">{asset}</span>
                    {assetIdx < path.length - 1 && (
                      <span className="text-xs text-red-400 ml-auto">&darr;</span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
