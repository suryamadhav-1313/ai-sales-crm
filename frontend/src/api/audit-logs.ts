import apiClient from './client'
import type { PaginatedResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export interface AuditLog {
  id: string
  action: string
  entityType: string
  entityId: string
  changes: Record<string, unknown>
  actorId: string
  actorName: string
  workspaceId: string
  createdAt: string
}

export const auditLogsApi = {
  list: (params?: QueryParams) =>
    apiClient.get<PaginatedResponse<AuditLog>>(`/audit-logs?${buildQueryString(params as Record<string, unknown>)}`),
}
