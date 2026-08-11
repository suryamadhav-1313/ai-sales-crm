import apiClient from './client'
import type { Email, SendEmailRequest, PaginatedResponse, ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const emailsApi = {
  list: (params?: QueryParams & { relatedToType?: string; relatedToId?: string }) =>
    apiClient.get<ApiResponse<PaginatedResponse<Email>>>(`/emails?${buildQueryString(params as Record<string, unknown>)}`),

  send: (data: SendEmailRequest) =>
    apiClient.post<ApiResponse<Email>>('/emails/send', data),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Email>>(`/emails/${id}`),
}
