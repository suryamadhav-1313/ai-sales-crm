import { useState } from 'react'
import { Card, CardContent, Button, Input } from '@/components/ui'
import { aiApi } from '@/api/ai'

export function LeadScoringPage() {
  const [leadId, setLeadId] = useState('')
  const [result, setResult] = useState<{ score: number; reasoning: string } | null>(null)
  const [loading, setLoading] = useState(false)

  const handleScore = async () => {
    if (!leadId.trim()) return
    setLoading(true)
    try {
      const res = await aiApi.scoreLead(leadId)
      setResult(res.data.data)
    } catch {
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Lead Scoring</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Score leads based on AI analysis</p>
      </div>
      <Card>
        <CardContent>
          <div className="space-y-4">
            <Input label="Lead ID" placeholder="Enter the lead ID to score" value={leadId} onChange={(e) => setLeadId(e.target.value)} />
            <Button onClick={handleScore} loading={loading}>Score Lead</Button>
          </div>
        </CardContent>
      </Card>
      {result && (
        <Card>
          <CardContent>
            <h3 className="mb-4 text-lg font-semibold">Scoring Result</h3>
            <div className="flex items-center gap-4">
              <div className="flex h-24 w-24 items-center justify-center rounded-full bg-brand-100 text-3xl font-bold text-brand-700 dark:bg-brand-900 dark:text-brand-200">{result.score}</div>
              <p className="text-gray-600 dark:text-gray-400">{result.reasoning}</p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
