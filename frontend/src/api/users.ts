import apiClient from './client'
import type { User, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const usersApi = {
  list: (params?: QueryParams) =>
    apiClient.get<PaginatedResponse<User>>(`/users?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<User>>(`/users/${id}`),

  update: (id: string, data: Partial<User>) =>
    apiClient.put<ApiResponse<User>>(`/users/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/users/${id}`),
}
