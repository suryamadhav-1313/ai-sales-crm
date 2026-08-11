import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { companiesApi } from '@/api/companies'
import { Card, Table, Button, Input } from '@/components/ui'
import { useDebounce } from '@/hooks/useDebounce'
import type { Company, QueryParams } from '@/types'

export function CompanyListPage() {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebounce(search, 300)

  const params: QueryParams = { page, perPage: 15, search: debouncedSearch || undefined }

  const { data, isLoading } = useQuery({
    queryKey: ['companies', params],
    queryFn: () => companiesApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'name', label: 'Name' },
    { key: 'industry', label: 'Industry' },
    { key: 'email', label: 'Email' },
    { key: 'phone', label: 'Phone' },
    { key: 'city', label: 'City' },
    { key: 'createdAt', label: 'Created', render: (item: Company) => new Date(item.createdAt).toLocaleDateString() },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Companies</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Manage companies and organizations</p>
        </div>
        <Link to="/companies/new"><Button>Add Company</Button></Link>
      </div>
      <Card>
        <div className="mb-4"><Input placeholder="Search companies..." value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }} /></div>
        <Table columns={columns} data={data?.data || []} keyExtractor={(item) => item.id} loading={isLoading} onRowClick={(item) => window.location.href = `/companies/${item.id}`} />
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
