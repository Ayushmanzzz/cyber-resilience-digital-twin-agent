import { useState, useCallback, useEffect } from "react"
import type { RoadmapResponse } from "@/lib/types"
import { fetchRoadmap } from "@/lib/api/agent"

export function useRoadmap() {
  const [roadmap, setRoadmap] = useState<RoadmapResponse | null>(null)
  const [loading, setLoading] = useState(false)

  const refreshRoadmap = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchRoadmap()
      setRoadmap(data)
    } catch {
      setRoadmap(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshRoadmap()
  }, [refreshRoadmap])

  return {
    roadmap,
    loading,
    refreshRoadmap,
  }
}
