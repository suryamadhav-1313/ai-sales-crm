import apiClient from './client'
import type { Contact, CreateContactRequest, UpdateContactRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const contactsApi = {
  list: (params?: QueryParams) =>
    apiClient.get<ApiResponse<PaginatedResponse<Contact>>>(`/contacts?${buildQueryString(params as Record<string, unknown>)}`),

  getByCustomer: (customerId: string) =>
    apiClient.get<ApiResponse<Contact[]>>(`/customers/${customerId}/contacts`),

  create: (data: CreateContactRequest) =>
    apiClient.post<ApiResponse<Contact>>('/contacts', data),

  update: (id: string, data: UpdateContactRequest) =>
    apiClient.put<ApiResponse<Contact>>(`/contacts/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/contacts/${id}`),
}
