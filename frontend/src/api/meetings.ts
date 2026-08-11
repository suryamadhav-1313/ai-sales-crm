import apiClient from './client'
import type { Meeting, CreateMeetingRequest, UpdateMeetingRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const meetingsApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Meeting>>>(`/meetings?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Meeting>>(`/meetings/${id}`),

  create: (data: CreateMeetingRequest) =>
    apiClient.post<ApiResponse<Meeting>>('/meetings', data),

  update: (id: string, data: UpdateMeetingRequest) =>
    apiClient.put<ApiResponse<Meeting>>(`/meetings/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/meetings/${id}`),
}
