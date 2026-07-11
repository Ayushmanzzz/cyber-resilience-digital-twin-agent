import { useState, useCallback, useEffect } from "react"
import type { TwinMemorySummary } from "@/lib/types"
import { fetchTwinMemory } from "@/lib/api/agent"

export function useTwinMemory() {
  const [twinMemory, setTwinMemory] = useState<TwinMemorySummary | null>(null)
  const [loading, setLoading] = useState(false)

  const refreshMemory = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchTwinMemory()
      setTwinMemory(data)
    } catch {
      setTwinMemory(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshMemory()
  }, [refreshMemory])

  return {
    twinMemory,
    loading,
    refreshMemory,
  }
}
