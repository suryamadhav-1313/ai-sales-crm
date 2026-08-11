import apiClient from './client'
import type { Customer, CreateCustomerRequest, UpdateCustomerRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const customersApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Customer>>>(`/customers?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Customer>>(`/customers/${id}`),

  create: (data: CreateCustomerRequest) =>
    apiClient.post<ApiResponse<Customer>>('/customers', data),

  update: (id: string, data: UpdateCustomerRequest) =>
    apiClient.put<ApiResponse<Customer>>(`/customers/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/customers/${id}`),
}
