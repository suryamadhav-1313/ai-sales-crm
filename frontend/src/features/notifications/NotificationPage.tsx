import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { notificationsApi } from '@/api/notifications'
import { Card, CardContent, Button, Badge } from '@/components/ui'
import { formatRelativeTime } from '@/lib/utils'

export function NotificationPage() {
  const queryClient = useQueryClient()
  const [page, setPage] = useState(1)

  const { data, isLoading } = useQuery({
    queryKey: ['notifications', page],
    queryFn: () => notificationsApi.list({ page, perPage: 20 }).then((r) => r.data.data),
  })

  const markAllRead = useMutation({
    mutationFn: () => notificationsApi.markAllAsRead(),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['notifications'] }),
  })

  if (isLoading) return <div className="text-center py-12 text-gray-500">Loading...</div>

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Notifications</h1>
        </div>
        <Button variant="outline" size="sm" onClick={() => markAllRead.mutate()}>Mark all as read</Button>
      </div>
      <Card>
        <CardContent>
          {!data?.data?.length ? (
            <p className="text-center py-8 text-gray-500">No notifications</p>
          ) : (
            <div className="divide-y divide-gray-200 dark:divide-gray-700">
              {data.data.map((notif) => (
                <div key={notif.id} className={`flex items-start gap-3 py-3 ${!notif.isRead ? 'bg-brand-50/50 dark:bg-brand-900/20' : ''}`}>
                  <div className={`mt-1 h-2 w-2 rounded-full ${notif.isRead ? 'bg-transparent' : 'bg-brand-500'}`} />
                  <div className="flex-1">
                    <p className="font-medium text-gray-900 dark:text-white">{notif.title}</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">{notif.message}</p>
                    <p className="mt-1 text-xs text-gray-400 dark:text-gray-500">{formatRelativeTime(notif.createdAt)}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
