export interface TimelineEntry {
  time: number
  asset: string
  status: string
}

export interface Strategy {
  name: string
  estimated_assets_saved: number
  new_attack_depth: number
  estimated_downtime: string
}

export interface SimulationShape {
  timelines: TimelineEntry[]
  total_assets_impacted: number
  maximum_attack_depth: number
  critical_assets_impacted: number
}

export interface EvaluationShape {
  overall_risk: string
  confidence: number
  best_strategy: Strategy | null
}

export interface BeforeAfterShape {
  entryPoint: string
  risk: string
}
