"use client"

import { useState } from "react"
import { X, Plus, Wand2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { type Scenario } from "@/lib/types"

interface ScenarioBuilderProps {
  entryPoint: string
  onCancel: () => void
  onCreate: (scenario: Scenario) => void
}

export function ScenarioBuilder({ entryPoint, onCancel, onCreate }: ScenarioBuilderProps) {
  const [name, setName] = useState("")
  const [localEntryPoint, setLocalEntryPoint] = useState(entryPoint)
  const [goal, setGoal] = useState("")
  const [steps, setSteps] = useState<string[]>([""])
  const [description, setDescription] = useState("")
  const [parsing, setParsing] = useState(false)
  const [parseError, setParseError] = useState<string | null>(null)

  const updateStep = (index: number, value: string) => {
    setSteps((prev) => prev.map((s, i) => (i === index ? value : s)))
  }

  const addStep = () => {
    setSteps((prev) => [...prev, ""])
  }

  const removeStep = (index: number) => {
    setSteps((prev) => prev.filter((_, i) => i !== index))
  }

  const handleGenerate = async () => {
    if (!description.trim()) return
    setParsing(true)
    setParseError(null)

    try {
      const res = await fetch("http://localhost:8000/parse-scenario", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description: description.trim() }),
      })

      if (!res.ok) {
        throw new Error("Parse request failed")
      }

      const data = await res.json()

      if (data.name) setName(data.name)
      if (data.entry_point) setLocalEntryPoint(data.entry_point)
      if (data.goal) setGoal(data.goal)
      if (data.steps && data.steps.length > 0) setSteps(data.steps)
    } catch {
      setParseError("Could not extract enough information. Please complete the remaining fields manually.")
    } finally {
      setParsing(false)
    }
  }

  const handleCreate = () => {
    if (!name.trim()) return
    const nonEmpty = steps.filter((s) => s.trim())
    const scenario: Scenario = {
      id: `S-${Date.now()}`,
      name: name.trim(),
      entry_point: localEntryPoint.trim() || entryPoint,
      steps: nonEmpty.length > 0 ? nonEmpty : [name.trim()],
      goal: goal.trim(),
      created_by: "analyst",
      status: "pending",
    }
    onCreate(scenario)
  }

  return (
    <div className="space-y-3">
      <div>
        <span className="text-xs text-muted-foreground">Describe Attack</span>
        <div className="flex gap-1.5 mt-1">
          <Textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g. Attacker compromises HR-PC through phishing, steals credentials, moves laterally to HR-Server and encrypts Database."
            className="min-h-[72px] text-xs"
          />
        </div>
        <div className="flex mt-1.5">
          <Button
            variant="secondary"
            size="sm"
            className="w-full gap-1.5 text-xs"
            onClick={handleGenerate}
            disabled={parsing || !description.trim()}
          >
            <Wand2 className="h-3.5 w-3.5" />
            {parsing ? "Generating..." : "Generate Scenario"}
          </Button>
        </div>
        {parseError && (
          <p className="text-xs text-amber-600 mt-1">{parseError}</p>
        )}
      </div>

      <hr className="border-border" />

      <div>
        <span className="text-xs text-muted-foreground">Scenario Name</span>
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Enter scenario name"
          className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        />
      </div>

      <div>
        <span className="text-xs text-muted-foreground">Entry Point</span>
        <input
          type="text"
          value={localEntryPoint}
          onChange={(e) => setLocalEntryPoint(e.target.value)}
          placeholder="e.g. HR-PC"
          className="flex w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        />
      </div>

      <div>
        <span className="text-xs text-muted-foreground">Goal</span>
        <Textarea
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="What is the goal of this scenario?"
          className="min-h-[60px]"
        />
      </div>

      <div>
        <span className="text-xs text-muted-foreground">Attack Steps</span>
        <div className="space-y-1.5 mt-1">
          {steps.map((step, i) => (
            <div key={i} className="flex gap-1">
              <input
                type="text"
                value={step}
                onChange={(e) => updateStep(i, e.target.value)}
                placeholder={`Step ${i + 1}`}
                className="flex-1 rounded-md border border-input bg-background px-3 py-1.5 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
              />
              <Button variant="ghost" size="icon" className="h-8 w-8 shrink-0" onClick={() => removeStep(i)}>
                <X className="h-3.5 w-3.5" />
              </Button>
            </div>
          ))}
          <Button variant="outline" size="sm" className="w-full text-xs gap-1" onClick={addStep}>
            <Plus className="h-3 w-3" />
            Add Step
          </Button>
        </div>
      </div>

      <div className="flex gap-2 pt-1">
        <Button variant="outline" size="sm" className="flex-1" onClick={onCancel}>
          Cancel
        </Button>
        <Button variant="default" size="sm" className="flex-1" onClick={handleCreate} disabled={!name.trim()}>
          Create Scenario
        </Button>
      </div>
    </div>
  )
}
