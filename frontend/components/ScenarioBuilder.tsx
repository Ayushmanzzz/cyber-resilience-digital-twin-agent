"use client"

import { useState } from "react"
import { X, Plus, Wand2, LayoutTemplate, FileText, PenTool } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import { Card, CardContent } from "@/components/ui/card"
import { type Scenario } from "@/lib/types"
import { scenarioTemplates, type ScenarioTemplate } from "@/lib/scenarioTemplates"

type CreationMethod = "template" | "nl" | "manual"

const severityColors: Record<string, string> = {
  low: "bg-green-100 text-green-800",
  medium: "bg-yellow-100 text-yellow-800",
  high: "bg-orange-100 text-orange-800",
  critical: "bg-red-100 text-red-800",
}

interface ScenarioBuilderProps {
  entryPoint: string
  onCancel: () => void
  onCreate: (scenario: Scenario) => void
}

export function ScenarioBuilder({ entryPoint, onCancel, onCreate }: ScenarioBuilderProps) {
  const [method, setMethod] = useState<CreationMethod>("nl")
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

  const applyTemplate = (tpl: ScenarioTemplate) => {
    setName(tpl.name)
    setLocalEntryPoint(tpl.entry_point)
    setGoal(tpl.goal)
    setSteps(tpl.steps.length > 0 ? [...tpl.steps] : [""])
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
        <span className="text-xs text-muted-foreground font-medium">Choose Scenario Creation Method</span>
        <div className="flex gap-3 mt-1.5">
          <label className="flex items-center gap-1.5 cursor-pointer">
            <input
              type="radio"
              name="creation-method"
              checked={method === "template"}
              onChange={() => setMethod("template")}
              className="h-3.5 w-3.5"
            />
            <LayoutTemplate className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="text-xs">Template Library</span>
          </label>
          <label className="flex items-center gap-1.5 cursor-pointer">
            <input
              type="radio"
              name="creation-method"
              checked={method === "nl"}
              onChange={() => setMethod("nl")}
              className="h-3.5 w-3.5"
            />
            <FileText className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="text-xs">Natural Language</span>
          </label>
          <label className="flex items-center gap-1.5 cursor-pointer">
            <input
              type="radio"
              name="creation-method"
              checked={method === "manual"}
              onChange={() => setMethod("manual")}
              className="h-3.5 w-3.5"
            />
            <PenTool className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="text-xs">Manual Builder</span>
          </label>
        </div>
      </div>

      {method === "template" && (
        <div className="space-y-2">
          <span className="text-xs text-muted-foreground font-medium">Template Library</span>
          <div className="grid grid-cols-2 gap-2 max-h-[260px] overflow-y-auto pr-1">
            {scenarioTemplates.map((tpl) => (
              <Card
                key={tpl.id}
                className="cursor-pointer hover:border-primary/50 transition-colors"
                onClick={() => applyTemplate(tpl)}
              >
                <CardContent className="p-2.5 space-y-1.5">
                  <div className="flex items-start justify-between gap-1">
                    <span className="text-xs font-medium leading-tight">{tpl.name}</span>
                    <span className={`inline-block px-1.5 py-0.5 rounded text-[10px] font-medium leading-tight shrink-0 ${severityColors[tpl.severity]}`}>
                      {tpl.severity}
                    </span>
                  </div>
                  <p className="text-[10px] text-muted-foreground leading-tight line-clamp-2">{tpl.description}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      )}

      {method === "nl" && (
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
      )}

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
