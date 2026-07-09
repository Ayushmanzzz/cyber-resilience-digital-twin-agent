import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"

interface AgentResult {
  evaluation: string
  confidence: number
  plan: string[]
  recommendation: string
}

interface ResultCardProps {
  result: AgentResult
}

export function ResultCard({ result }: ResultCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Results</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <h4 className="font-semibold text-sm text-muted-foreground">Overall Risk</h4>
          <p className="text-lg">{result.evaluation}</p>
        </div>
        <div>
          <h4 className="font-semibold text-sm text-muted-foreground">Confidence</h4>
          <p className="text-lg">{result.confidence.toFixed(2)}</p>
        </div>
        <div>
          <h4 className="font-semibold text-sm text-muted-foreground">Plan</h4>
          <ul className="list-disc list-inside space-y-1">
            {result.plan.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ul>
        </div>
        <div>
          <h4 className="font-semibold text-sm text-muted-foreground">Recommendation</h4>
          <p>{result.recommendation}</p>
        </div>
      </CardContent>
    </Card>
  )
}
