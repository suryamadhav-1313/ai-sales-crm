import { Link } from 'react-router-dom'
import { Card, CardContent } from '@/components/ui'

const tools = [
  { title: 'Email Generator', description: 'Generate professional emails with AI', path: '/ai/email-generator', icon: '✉' },
  { title: 'Lead Scoring', description: 'Score leads based on AI analysis', path: '/ai/lead-scoring', icon: '🎯' },
  { title: 'Follow-up Suggestions', description: 'Get AI-powered follow-up suggestions', path: '/ai/follow-up', icon: '💡' },
  { title: 'Note Summarization', description: 'Summarize customer notes with AI', path: '/ai/summarize', icon: '📝' },
]

export function AIIndexPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">AI Tools</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">Leverage AI to boost your sales productivity</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {tools.map((tool) => (
          <Link key={tool.path} to={tool.path}>
            <Card className="transition-shadow hover:shadow-md">
              <CardContent>
                <div className="mb-3 text-3xl">{tool.icon}</div>
                <h3 className="font-semibold text-gray-900 dark:text-white">{tool.title}</h3>
                <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">{tool.description}</p>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  )
}
