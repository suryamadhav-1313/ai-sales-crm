import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { leadsApi } from '@/api/leads'
import { Card, CardContent, Button, Badge, Spinner } from '@/components/ui'
import { formatDate, getStatusColor } from '@/lib/utils'

export function LeadDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: lead, isLoading } = useQuery({
    queryKey: ['lead', id],
    queryFn: () => leadsApi.getById(id!).then((r) => r.data.data),
    enabled: !!id,
  })

  if (isLoading) return <div className="flex justify-center py-12"><Spinner size="lg" /></div>
  if (!lead) return <div className="text-center py-12 text-gray-500">Lead not found</div>

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <Link to="/leads" className="text-sm text-brand-600">&larr; Back to Leads</Link>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">{lead.name}</h1>
        </div>
        <Link to={`/leads/${id}/edit`}><Button variant="outline">Edit</Button></Link>
      </div>
      <div className="grid gap-6 md:grid-cols-2">
        <Card><CardContent><h3 className="mb-4 text-lg font-semibold">Contact Info</h3><dl className="space-y-3">
          <div><dt className="text-sm text-gray-500">Email</dt><dd className="text-gray-900 dark:text-white">{lead.email}</dd></div>
          {lead.phone && <div><dt className="text-sm text-gray-500">Phone</dt><dd className="text-gray-900 dark:text-white">{lead.phone}</dd></div>}
          {lead.companyName && <div><dt className="text-sm text-gray-500">Company</dt><dd className="text-gray-900 dark:text-white">{lead.companyName}</dd></div>}
          {lead.jobTitle && <div><dt className="text-sm text-gray-500">Job Title</dt><dd className="text-gray-900 dark:text-white">{lead.jobTitle}</dd></div>}
        </dl></CardContent></Card>
        <Card><CardContent><h3 className="mb-4 text-lg font-semibold">Lead Details</h3><dl className="space-y-3">
          <div><dt className="text-sm text-gray-500">Status</dt><dd><Badge className={getStatusColor(lead.status)}>{lead.status}</Badge></dd></div>
          <div><dt className="text-sm text-gray-500">Score</dt><dd className="text-gray-900 dark:text-white font-semibold">{lead.score}</dd></div>
          <div><dt className="text-sm text-gray-500">Source</dt><dd className="text-gray-900 dark:text-white capitalize">{lead.source}</dd></div>
          <div><dt className="text-sm text-gray-500">Created</dt><dd className="text-gray-900 dark:text-white">{formatDate(lead.createdAt)}</dd></div>
          {(Array.isArray(lead.tags) ? lead.tags : []).length > 0 && <div><dt className="text-sm text-gray-500">Tags</dt><dd className="mt-1 flex flex-wrap gap-1">{(Array.isArray(lead.tags) ? lead.tags : []).map(t => <Badge key={t}>{t}</Badge>)}</dd></div>}
        </dl></CardContent></Card>
      </div>
    </div>
  )
}
