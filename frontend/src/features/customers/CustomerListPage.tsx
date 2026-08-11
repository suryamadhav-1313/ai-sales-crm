import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { customersApi } from '@/api/customers'
import { Card, Table, Button, Badge, Input } from '@/components/ui'
import { useDebounce } from '@/hooks/useDebounce'
import type { Customer, QueryParams } from '@/types'

export function CustomerListPage() {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebounce(search, 300)

  const params: QueryParams = { page, perPage: 15, search: debouncedSearch || undefined }

  const { data, isLoading } = useQuery({
    queryKey: ['customers', params],
    queryFn: () => customersApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'firstName', label: 'Name', render: (item: Customer) => `${item.firstName} ${item.lastName}` },
    { key: 'email', label: 'Email' },
    { key: 'companyName', label: 'Company' },
    { key: 'phone', label: 'Phone' },
    { key: 'createdAt', label: 'Created', render: (item: Customer) => new Date(item.createdAt).toLocaleDateString() },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Customers</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Manage your customer relationships</p>
        </div>
        <Link to="/customers/new">
          <Button>Add Customer</Button>
        </Link>
      </div>

      <Card>
        <div className="mb-4">
          <Input
            placeholder="Search customers..."
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          />
        </div>
        <Table
          columns={columns}
          data={data?.data || []}
          keyExtractor={(item) => item.id}
          loading={isLoading}
          onRowClick={(item) => window.location.href = `/customers/${item.id}`}
        />
        {data?.meta && (
          <div className="mt-4 flex items-center justify-between">
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Page {data.meta.currentPage} of {data.meta.lastPage} ({data.meta.total} total)
            </p>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
                Previous
              </Button>
              <Button variant="outline" size="sm" disabled={page >= (data?.meta?.lastPage || 1)} onClick={() => setPage((p) => p + 1)}>
                Next
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  )
}
