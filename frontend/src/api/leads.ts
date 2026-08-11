import apiClient from './client'
import type { Lead, CreateLeadRequest, UpdateLeadRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const leadsApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Lead>>>(`/leads?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Lead>>(`/leads/${id}`),

  create: (data: CreateLeadRequest) =>
    apiClient.post<ApiResponse<Lead>>('/leads', data),

  update: (id: string, data: UpdateLeadRequest) =>
    apiClient.put<ApiResponse<Lead>>(`/leads/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/leads/${id}`),

  updateStatus: (id: string, status: string) =>
    apiClient.patch<ApiResponse<Lead>>(`/leads/${id}/status`, { status }),
}
