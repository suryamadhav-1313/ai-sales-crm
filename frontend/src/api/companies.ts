import apiClient from './client'
import type { Company, CreateCompanyRequest, UpdateCompanyRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const companiesApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Company>>>(`/companies?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Company>>(`/companies/${id}`),

  create: (data: CreateCompanyRequest) =>
    apiClient.post<ApiResponse<Company>>('/companies', data),

  update: (id: string, data: UpdateCompanyRequest) =>
    apiClient.put<ApiResponse<Company>>(`/companies/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/companies/${id}`),
}
