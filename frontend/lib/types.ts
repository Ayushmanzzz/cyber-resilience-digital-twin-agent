export interface Scenario {
  id: string
  name: string
  entry_point: string
  steps: string[]
  goal: string
  created_by: string
  status: "pending" | "completed"
}

export interface Asset {
  id: string
  type?: string
  critical?: boolean
  connected_to?: string[]
}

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

export interface AgentResponse {
  evaluation: string
  confidence: number
  plan: string[]
  recommendation: string
  mission: string
  world_state?: WorldStateShape
  attack_model?: string
  root_cause_analysis?: {
    attack_model: string
    entry_point: string
    target_asset: string
    primary_attack_path: string
    attack_depth: number
    assets_compromised: number
    critical_assets_compromised: number
    root_causes: string[]
    failed_controls: string[]
    recommended_priorities: string[]
    attack_summary: string
    narrative: string
  }
  predictive_risk?: {
    highest_risk_asset: string
    predicted_next_target: string
    predicted_attack_path: string
    predicted_attack_depth: number
    predicted_network_risk: string
    confidence: number
    reasoning: string
    top_risk_assets: Array<{ asset: string; risk_score: number }>
  }
  experiment_recommendations?: Array<{
    title: string
    description: string
    priority: string
    reason: string
    recommended_attack_model: string
    recommended_entry_point: string
    expected_learning: string
    estimated_risk: string
  }>
  twin_intelligence?: Array<{
    id: string
    category: string
    title: string
    description: string
    severity: string
    confidence: number
    supporting_evidence: string
    recommendation: string
  }>
}

export interface WorldStateShape {
  assets?: Asset[]
  entry_point?: string
  target?: string
  attack_paths?: string[][]
  simulation?: SimulationShape
  evaluation?: EvaluationShape
  scenario_metadata?: {
    scenario_id: string
    scenario_name: string
    entry_point: string
    goal: string
    steps: string[]
  }
}

export interface AgentResult {
  evaluation: string
  confidence: number
  plan: string[]
  recommendation: string
}

export interface TwinMemorySummary {
  simulation_count: number
  top_attacked_assets: { asset: string; count: number }[]
  top_entry_points: { entry_point: string; count: number }[]
  most_common_attack_paths: { path: string; count: number }[]
  most_impacted_critical_assets: { asset: string; count: number }[]
  most_recommended_mitigations: { mitigation: string; count: number }[]
}

export interface RoadmapItem {
  priority: number
  title: string
  reason: string
  expected_risk_reduction: string
  implementation_effort: string
  confidence: number
  supporting_evidence: string
}

export interface RoadmapResponse {
  overall_goal: string
  current_risk: string
  projected_risk: string
  roadmap: RoadmapItem[]
  summary: string
}

export interface ComparisonMetrics {
  risk_before: string
  risk_after: string
  assets_impacted_before: number
  assets_impacted_after: number
  maximum_depth_before: number
  maximum_depth_after: number
  critical_assets_saved: number
  recommended_strategy: string | null
}

export interface CounterfactualResponse {
  baseline: Record<string, unknown>
  counterfactual: Record<string, unknown>
  comparison: ComparisonMetrics
}
