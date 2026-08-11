import apiClient from './client'
import type { Deal, Pipeline, PipelineStage, CreateDealRequest, UpdateDealRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const dealsApi = {
  list: (params?: QueryParams & { pipelineId?: string; stageId?: string }) =>
    apiClient.get<ApiResponse<PaginatedResponse<Deal>>>(`/deals?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Deal>>(`/deals/${id}`),

  create: (data: CreateDealRequest) =>
    apiClient.post<ApiResponse<Deal>>('/deals', data),

  update: (id: string, data: UpdateDealRequest) =>
    apiClient.put<ApiResponse<Deal>>(`/deals/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/deals/${id}`),

  updateStage: (id: string, stageId: string) =>
    apiClient.patch<ApiResponse<Deal>>(`/deals/${id}/stage`, { stageId }),

  pipelines: {
    list: () =>
      apiClient.get<ApiResponse<Pipeline[]>>('/pipelines'),

    getById: (id: string) =>
      apiClient.get<ApiResponse<Pipeline>>(`/pipelines/${id}`),
  },
}
