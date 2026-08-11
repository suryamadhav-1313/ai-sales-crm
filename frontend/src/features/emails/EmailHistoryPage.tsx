import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { emailsApi } from '@/api/emails'
import { Card, Table, Badge } from '@/components/ui'
import { formatDateTime } from '@/lib/utils'
import type { Email, QueryParams } from '@/types'

export function EmailHistoryPage() {
  const [page] = useState(1)
  const params: QueryParams = { page, perPage: 15 }

  const { data, isLoading } = useQuery({
    queryKey: ['emails', params],
    queryFn: () => emailsApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'subject', label: 'Subject' },
    { key: 'from', label: 'From' },
    { key: 'direction', label: 'Direction', render: (item: Email) => <Badge variant={item.direction === 'sent' ? 'info' : 'success'}>{item.direction}</Badge> },
    { key: 'status', label: 'Status', render: (item: Email) => <Badge variant={item.status === 'sent' ? 'success' : 'warning'}>{item.status}</Badge> },
    { key: 'sentAt', label: 'Sent At', render: (item: Email) => item.sentAt ? formatDateTime(item.sentAt) : '-' },
  ]

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Email History</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400">View all sent and received emails</p>
      </div>
      <Card>
        <Table columns={columns} data={data?.data || []} keyExtractor={(item) => item.id} loading={isLoading} emptyMessage="No emails found" />
      </Card>
    </div>
  )
}
