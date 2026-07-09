export interface Scenario {
  id: string
  name: string
  entry_point: string
  steps: string[]
  goal: string
  created_by: string
  status: "pending" | "completed"
}
