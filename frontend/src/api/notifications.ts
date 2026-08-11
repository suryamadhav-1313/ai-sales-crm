import apiClient from './client'
import type { Notification, PaginatedResponse, ApiResponse } from '@/types'

export const notificationsApi = {
  list: (params?: { page?: number; perPage?: number }) =>
    apiClient.get<ApiResponse<PaginatedResponse<Notification>>>('/notifications', { params }),

  markAsRead: (id: string) =>
    apiClient.patch<ApiResponse>(`/notifications/${id}/read`),

  markAllAsRead: () =>
    apiClient.patch<ApiResponse>('/notifications/read-all'),

  getUnreadCount: () =>
    apiClient.get<ApiResponse<{ count: number }>>('/notifications/unread-count'),
}
