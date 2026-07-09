"use client"

import { memo } from "react"
import { Handle, Position, type NodeProps } from "@xyflow/react"
import { cn } from "@/lib/utils"

export type AssetNodeData = Record<string, unknown> & {
  label: string
  type: string
  critical: boolean
  isEntryPoint: boolean
  isTarget: boolean
  connections: string[]
  hasScenario: boolean
  compromised: boolean
}

function AssetNodeComponent({ data }: NodeProps) {
  const { label, type, critical, isEntryPoint, isTarget, hasScenario, compromised } = data as unknown as AssetNodeData

  const borderColor = compromised
    ? "border-red-500"
    : critical
      ? "border-red-500"
      : isEntryPoint
        ? "border-blue-500"
        : isTarget
          ? "border-amber-500"
          : "border-gray-300"

  const bgColor = compromised
    ? "bg-red-50"
    : critical
      ? "bg-red-50"
      : isEntryPoint
        ? "bg-blue-50"
      : isTarget
        ? "bg-amber-50"
        : "bg-white"

  return (
    <div
      className={cn(
        "px-4 py-3 rounded-lg border-2 shadow-sm min-w-[160px]",
        borderColor,
        bgColor,
        hasScenario && "ring-2 ring-purple-500",
        compromised && "animate-pulse",
      )}
    >
      <Handle type="target" position={Position.Top} className="!bg-gray-400" />
      <div className="font-semibold text-sm">{label}</div>
      <div className="text-xs text-muted-foreground">{type}</div>
      <div className="mt-1 flex flex-wrap gap-1">
        {compromised && (
          <span className="text-[10px] font-bold text-white bg-red-600 px-1.5 py-0.5 rounded">
            COMPROMISED
          </span>
        )}
        {critical && (
          <span className="text-[10px] font-bold text-white bg-red-500 px-1.5 py-0.5 rounded">
            CRITICAL
          </span>
        )}
        {isEntryPoint && (
          <span className="text-[10px] font-bold text-blue-700 bg-blue-200 px-1.5 py-0.5 rounded">
            ENTRY
          </span>
        )}
        {isTarget && (
          <span className="text-[10px] font-bold text-amber-700 bg-amber-200 px-1.5 py-0.5 rounded">
            TARGET
          </span>
        )}
        {hasScenario && (
          <span className="text-[10px] font-bold text-purple-700 bg-purple-200 px-1.5 py-0.5 rounded">
            SCENARIO
          </span>
        )}
      </div>
      <Handle type="source" position={Position.Bottom} className="!bg-gray-400" />
    </div>
  )
}

export const AssetNode = memo(AssetNodeComponent)
