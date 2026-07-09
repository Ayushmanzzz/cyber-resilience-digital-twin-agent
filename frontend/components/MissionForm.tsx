"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { LoadingSpinner } from "@/components/LoadingSpinner"
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert"
import { AlertCircle } from "lucide-react"

interface MissionFormProps {
  onResult: (result: unknown) => void
}

export function MissionForm({ onResult }: MissionFormProps) {
  const [mission, setMission] = useState("Assess ransomware resilience")
  const [worldState, setWorldState] = useState<Record<string, unknown> | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [fileName, setFileName] = useState<string | null>(null)

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setError(null)
    setFileName(file.name)

    const reader = new FileReader()
    reader.onload = (event) => {
      try {
        const parsed = JSON.parse(event.target?.result as string)
        setWorldState(parsed)
      } catch {
        setError("Invalid JSON file. Please upload a valid .json file.")
        setFileName(null)
        setWorldState(null)
      }
    }
    reader.readAsText(file)
  }

  const handleSubmit = async () => {
    setError(null)
    setLoading(true)

    try {
      const res = await fetch("http://localhost:8000/run-agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          mission,
          world_state: worldState ?? {},
        }),
      })

      if (!res.ok) {
        const text = await res.text()
        throw new Error(text || `Server error: ${res.status}`)
      }

      const data = await res.json()
      onResult(data)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Network error. Is the backend running?")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4">
      <div>
        <label htmlFor="mission" className="block text-sm font-medium mb-1">
          Mission
        </label>
        <Textarea
          id="mission"
          value={mission}
          onChange={(e) => setMission(e.target.value)}
          rows={3}
        />
      </div>

      <div>
        <label htmlFor="json-upload" className="block text-sm font-medium mb-1">
          World State (JSON file)
        </label>
        <input
          id="json-upload"
          type="file"
          accept=".json"
          onChange={handleFileUpload}
          className="block w-full text-sm text-muted-foreground file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-primary file:text-primary-foreground hover:file:bg-primary/90"
        />
        {fileName && <p className="text-xs text-muted-foreground mt-1">Loaded: {fileName}</p>}
      </div>

      <Button onClick={handleSubmit} disabled={loading}>
        {loading && <LoadingSpinner />}
        {loading ? "Running..." : "Run Agent"}
      </Button>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
    </div>
  )
}
