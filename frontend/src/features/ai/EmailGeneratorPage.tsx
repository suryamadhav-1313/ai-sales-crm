import { useState } from 'react'
import { Card, CardContent, Button, Input } from '@/components/ui'
import { aiApi } from '@/api/ai'

export function EmailGeneratorPage() {
  const [prompt, setPrompt] = useState('')
  const [result, setResult] = useState<{ subject: string; body: string } | null>(null)
  const [loading, setLoading] = useState(false)

  const handleGenerate = async () => {
    if (!prompt.trim()) return
    setLoading(true)
    try {
      const res = await aiApi.generateEmail({ prompt })
      setResult(res.data.data)
    } catch {
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Email Generator</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Generate professional emails with AI</p>
      </div>
      <Card>
        <CardContent>
          <div className="space-y-4">
            <Input
              label="Describe the email you want to generate"
              placeholder="e.g., Write a follow-up email to a prospect who hasn't responded in a week..."
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <Button onClick={handleGenerate} loading={loading}>Generate Email</Button>
          </div>
        </CardContent>
      </Card>
      {result && (
        <Card>
          <CardContent>
            <h3 className="mb-2 text-lg font-semibold">Generated Email</h3>
            <div className="space-y-3">
              <div><span className="text-sm font-medium text-gray-500">Subject:</span><p className="text-gray-900 dark:text-white">{result.subject}</p></div>
              <div><span className="text-sm font-medium text-gray-500">Body:</span><p className="mt-1 whitespace-pre-wrap text-gray-900 dark:text-white">{result.body}</p></div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
