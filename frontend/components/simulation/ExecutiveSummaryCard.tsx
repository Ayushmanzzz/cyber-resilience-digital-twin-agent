"use client"

import { Card, CardContent } from "@/components/ui/card"

interface ExecutiveSummaryCardProps {
  attackType: string
  entryPoint: string
  target: string | undefined
  totalAssetsImpacted: number
  maximumAttackDepth: number
  attackPathCount: number
  bestStrategy: string | null
}

export function ExecutiveSummaryCard({
  attackType,
  entryPoint,
  target,
  totalAssetsImpacted,
  maximumAttackDepth,
  attackPathCount,
  bestStrategy,
}: ExecutiveSummaryCardProps) {
  const summary = [
    `A ${attackType.replace(/_/g, " ")} simulation beginning at ${entryPoint}`,
    target ? `reached ${target}` : "propagated through the network",
    `through ${attackPathCount} attack path${attackPathCount !== 1 ? "s" : ""}.`,
    `${totalAssetsImpacted} asset${totalAssetsImpacted !== 1 ? "s became" : " became"} compromised.`,
    `Maximum propagation depth was ${maximumAttackDepth}.`,
    bestStrategy
      ? `The recommended containment strategy is ${bestStrategy}.`
      : "No containment strategy is available.",
  ].join(" ")

  return (
    <Card>
      <CardContent className="pt-6">
        <p className="text-sm leading-relaxed">{summary}</p>
      </CardContent>
    </Card>
  )
}
