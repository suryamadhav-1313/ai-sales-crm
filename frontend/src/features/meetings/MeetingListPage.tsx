import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { meetingsApi } from '@/api/meetings'
import { Card, Table, Button, Badge } from '@/components/ui'
import { getStatusColor, formatDateTime } from '@/lib/utils'
import type { Meeting, QueryParams } from '@/types'

export function MeetingListPage() {
  const [page, setPage] = useState(1)
  const params: QueryParams = { page, perPage: 15 }

  const { data, isLoading } = useQuery({
    queryKey: ['meetings', params],
    queryFn: () => meetingsApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'title', label: 'Title' },
    { key: 'type', label: 'Type', render: (item: Meeting) => <span className="capitalize">{item.type.replace('_', ' ')}</span> },
    { key: 'startTime', label: 'Start', render: (item: Meeting) => formatDateTime(item.startTime) },
    { key: 'endTime', label: 'End', render: (item: Meeting) => formatDateTime(item.endTime) },
    { key: 'status', label: 'Status', render: (item: Meeting) => <Badge className={getStatusColor(item.status)}>{item.status}</Badge> },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Meetings</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Schedule and manage meetings</p>
        </div>
        <Button onClick={() => {}}>Schedule Meeting</Button>
      </div>
      <Card>
        <Table columns={columns} data={data?.data || []} keyExtractor={(item) => item.id} loading={isLoading} />
      </Card>
    </div>
  )
}
