"use client"

import { useCallback, useMemo } from "react"
import {
  ReactFlow,
  Background,
  Controls,
  type Edge,
  type NodeMouseHandler,
} from "@xyflow/react"
import "@xyflow/react/dist/style.css"
import { AssetNode, type AssetNodeData } from "./AssetNode"

const nodeTypes = { assetNode: AssetNode }

interface Asset {
  id: string
  type?: string
  critical?: boolean
  connected_to?: string[]
}

interface NetworkGraphProps {
  assets: Asset[]
  entryPoint?: string
  target?: string
  scenarioAssetIds: Set<string>
  attackPaths: string[][]
  compromisedAssetIds: Set<string>
  onNodeSelect?: (data: AssetNodeData) => void
}

export function NetworkGraph({ assets, entryPoint, target, scenarioAssetIds, attackPaths, compromisedAssetIds, onNodeSelect }: NetworkGraphProps) {
  const attackEdgeIds = useMemo(() => {
    const set = new Set<string>()
    for (const path of attackPaths) {
      for (let i = 0; i < path.length - 1; i++) {
        const key = [path[i], path[i + 1]].sort().join("::")
        set.add(key)
      }
    }
    return set
  }, [attackPaths])

  const { nodes, edges } = useMemo(() => {
    const totalAssets = assets.length
    const cols = Math.min(totalAssets, 4)
    const spacingX = 220
    const spacingY = 160

    const graphNodes = assets.map((asset, idx) => ({
      id: asset.id,
      type: "assetNode",
      position: {
        x: (idx % cols) * spacingX,
        y: Math.floor(idx / cols) * spacingY,
      },
      data: {
        label: asset.id,
        type: asset.type || "Unknown",
        critical: !!asset.critical,
        isEntryPoint: asset.id === entryPoint,
        isTarget: asset.id === target,
        connections: asset.connected_to || [],
        hasScenario: scenarioAssetIds.has(asset.id),
        compromised: compromisedAssetIds.has(asset.id),
      },
    }))

    const seen = new Set<string>()
    const graphEdges: Edge[] = []

    for (const asset of assets) {
      for (const neighbour of asset.connected_to || []) {
        const key = [asset.id, neighbour].sort().join("::")
        if (!seen.has(key)) {
          seen.add(key)
          const isAttack = attackEdgeIds.has(key)
          graphEdges.push({
            id: key,
            source: asset.id,
            target: neighbour,
            animated: isAttack,
            style: isAttack
              ? { stroke: "#ef4444", strokeWidth: 3 }
              : { stroke: "#94a3b8" },
          })
        }
      }
    }

    return { nodes: graphNodes, edges: graphEdges }
  }, [assets, entryPoint, target, scenarioAssetIds, attackEdgeIds, compromisedAssetIds])

  const handleNodeClick: NodeMouseHandler = useCallback(
    (_, node) => {
      onNodeSelect?.(node.data as unknown as AssetNodeData)
    },
    [onNodeSelect],
  )

  if (!assets.length) return null

  return (
    <div className="w-full h-[500px] border rounded-lg bg-card">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodeClick={handleNodeClick}
        fitView
        proOptions={{ hideAttribution: true }}
      >
        <Background />
        <Controls />
      </ReactFlow>
    </div>
  )
}
