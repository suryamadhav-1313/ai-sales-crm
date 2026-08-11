import { useState } from 'react'
import { Card, CardContent, Button, Input } from '@/components/ui'
import { aiApi } from '@/api/ai'

export function NoteSummarizationPage() {
  const [noteId, setNoteId] = useState('')
  const [summary, setSummary] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSummarize = async () => {
    if (!noteId.trim()) return
    setLoading(true)
    try {
      const res = await aiApi.summarizeNote(noteId)
      setSummary(res.data.data.summary)
    } catch {
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Note Summarization</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Summarize customer notes with AI</p>
      </div>
      <Card>
        <CardContent>
          <div className="space-y-4">
            <Input label="Note ID" placeholder="Enter the note ID to summarize" value={noteId} onChange={(e) => setNoteId(e.target.value)} />
            <Button onClick={handleSummarize} loading={loading}>Summarize</Button>
          </div>
        </CardContent>
      </Card>
      {summary && (
        <Card>
          <CardContent>
            <h3 className="mb-4 text-lg font-semibold">Summary</h3>
            <p className="text-gray-700 dark:text-gray-300">{summary}</p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
