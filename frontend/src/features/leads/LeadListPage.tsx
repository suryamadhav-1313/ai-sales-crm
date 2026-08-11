import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { leadsApi } from '@/api/leads'
import { Card, Table, Button, Input, Badge } from '@/components/ui'
import { useDebounce } from '@/hooks/useDebounce'
import { getStatusColor } from '@/lib/utils'
import type { Lead, QueryParams } from '@/types'

export function LeadListPage() {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebounce(search, 300)

  const params: QueryParams = { page, perPage: 15, search: debouncedSearch || undefined }

  const { data, isLoading } = useQuery({
    queryKey: ['leads', params],
    queryFn: () => leadsApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'name', label: 'Name' },
    { key: 'email', label: 'Email' },
    { key: 'companyName', label: 'Company' },
    { key: 'status', label: 'Status', render: (item: Lead) => <Badge className={getStatusColor(item.status)}>{item.status}</Badge> },
    { key: 'score', label: 'Score', render: (item: Lead) => <span className="font-medium">{item.score}</span> },
    { key: 'createdAt', label: 'Created', render: (item: Lead) => new Date(item.createdAt).toLocaleDateString() },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Leads</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Track and manage your leads</p>
        </div>
        <Link to="/leads/new"><Button>Add Lead</Button></Link>
      </div>
      <Card>
        <div className="mb-4"><Input placeholder="Search leads..." value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }} /></div>
        <Table columns={columns} data={data?.data || []} keyExtractor={(item) => item.id} loading={isLoading} onRowClick={(item) => window.location.href = `/leads/${item.id}`} />
        {data?.meta && (
          <div className="mt-4 flex items-center justify-between">
            <p className="text-sm text-gray-500">Page {data.meta.currentPage} of {data.meta.lastPage}</p>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>Previous</Button>
              <Button variant="outline" size="sm" disabled={page >= (data?.meta?.lastPage || 1)} onClick={() => setPage(p => p + 1)}>Next</Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}
