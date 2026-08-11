import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { tasksApi } from '@/api/tasks'
import { Card, Table, Button, Badge } from '@/components/ui'
import { getStatusColor, getPriorityColor, formatDate } from '@/lib/utils'
import type { Task, QueryParams } from '@/types'

export function TaskListPage() {
  const [page, setPage] = useState(1)
  const params: QueryParams = { page, perPage: 15 }

  const { data, isLoading } = useQuery({
    queryKey: ['tasks', params],
    queryFn: () => tasksApi.list(params).then((r) => r.data.data),
  })

  const columns = [
    { key: 'title', label: 'Title' },
    { key: 'status', label: 'Status', render: (item: Task) => <Badge className={getStatusColor(item.status)}>{item.status.replace('_', ' ')}</Badge> },
    { key: 'priority', label: 'Priority', render: (item: Task) => <Badge className={getPriorityColor(item.priority)}>{item.priority}</Badge> },
    { key: 'assignedToName', label: 'Assigned To' },
    { key: 'dueDate', label: 'Due Date', render: (item: Task) => item.dueDate ? formatDate(item.dueDate) : '-' },
  ]

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Tasks</h1>
          <p className="text-sm text-gray-500 dark:text-gray-400">Manage your tasks and to-dos</p>
        </div>
        <Button onClick={() => {}}>Add Task</Button>
      </div>
      <Card>
        <Table columns={columns} data={data?.data || []} keyExtractor={(item) => item.id} loading={isLoading} />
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
