import { useState } from 'react'
import { Card, CardContent, Button, Input } from '@/components/ui'
import { aiApi } from '@/api/ai'

export function FollowUpSuggestionsPage() {
  const [customerId, setCustomerId] = useState('')
  const [suggestions, setSuggestions] = useState<string[]>([])
  const [loading, setLoading] = useState(false)

  const handleSuggest = async () => {
    if (!customerId.trim()) return
    setLoading(true)
    try {
      const res = await aiApi.suggestFollowUp({ customerId })
      setSuggestions(res.data.data.suggestions)
    } catch {
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Follow-up Suggestions</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Get AI-powered suggestions for following up with customers</p>
      </div>
      <Card>
        <CardContent>
          <div className="space-y-4">
            <Input label="Customer ID" placeholder="Enter the customer ID" value={customerId} onChange={(e) => setCustomerId(e.target.value)} />
            <Button onClick={handleSuggest} loading={loading}>Get Suggestions</Button>
          </div>
        </CardContent>
      </Card>
      {suggestions.length > 0 && (
        <Card>
          <CardContent>
            <h3 className="mb-4 text-lg font-semibold">Suggestions</h3>
            <ul className="space-y-2">
              {suggestions.map((s, i) => (
                <li key={i} className="rounded-lg bg-gray-50 p-3 text-sm dark:bg-gray-800">{s}</li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
