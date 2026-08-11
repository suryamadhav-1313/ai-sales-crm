import { Card, CardContent } from '@/components/ui'

export function ReportsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Reports</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">View revenue reports and analytics</p>
      </div>
      <div className="grid gap-6 md:grid-cols-2">
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Revenue Report</h3><p className="text-gray-500 dark:text-gray-400">Quarterly and annual revenue breakdown with forecasts. Connect your backend to see live data.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Sales Performance</h3><p className="text-gray-500 dark:text-gray-400">Individual and team sales performance metrics. Connect your backend to see live data.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Conversion Funnel</h3><p className="text-gray-500 dark:text-gray-400">Lead-to-deal conversion funnel analysis. Connect your backend to see live data.</p></CardContent></Card>
        <Card><CardContent><h3 className="mb-2 text-lg font-semibold">Forecast</h3><p className="text-gray-500 dark:text-gray-400">AI-powered sales forecasting. Connect your backend to see live data.</p></CardContent></Card>
      </div>
    </div>
  )
}
