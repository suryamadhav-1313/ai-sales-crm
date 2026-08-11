import apiClient from './client'
import type { Task, CreateTaskRequest, UpdateTaskRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const tasksApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Task>>>(`/tasks?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Task>>(`/tasks/${id}`),

  create: (data: CreateTaskRequest) =>
    apiClient.post<ApiResponse<Task>>('/tasks', data),

  update: (id: string, data: UpdateTaskRequest) =>
    apiClient.put<ApiResponse<Task>>(`/tasks/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/tasks/${id}`),

  updateStatus: (id: string, status: string) =>
    apiClient.patch<ApiResponse<Task>>(`/tasks/${id}/status`, { status }),
}
