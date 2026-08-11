import apiClient from './client'
import type { Activity, PaginatedResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export const activitiesApi = {
  list: (params?: QueryParams & { relatedToType?: string; relatedToId?: string }) =>
    apiClient.get<PaginatedResponse<Activity>>(`/activities?${buildQueryString(params as Record<string, unknown>)}`),
}
