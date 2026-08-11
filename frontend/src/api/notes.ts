import apiClient from './client'
import type { ApiResponse, QueryParams } from '@/types'
import { buildQueryString } from '@/lib/utils'

export interface Note {
  id: string
  content: string
  summary?: string
  createdById: string
  createdByName: string
  relatedToType: 'customer' | 'deal' | 'company' | 'lead' | 'meeting'
  relatedToId: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface CreateNoteRequest {
  content: string
  relatedToType: 'customer' | 'deal' | 'company' | 'lead' | 'meeting'
  relatedToId: string
}

export type UpdateNoteRequest = Partial<CreateNoteRequest>

export const notesApi = {
  list: (params?: QueryParams & { relatedToType?: string; relatedToId?: string }) =>
    apiClient.get<{ data: Note[]; meta: { total: number } }>(`/notes?${buildQueryString(params as Record<string, unknown>)}`),

  getById: (id: string) =>
    apiClient.get<ApiResponse<Note>>(`/notes/${id}`),

  create: (data: CreateNoteRequest) =>
    apiClient.post<ApiResponse<Note>>('/notes', data),

  update: (id: string, data: UpdateNoteRequest) =>
    apiClient.put<ApiResponse<Note>>(`/notes/${id}`, data),

  delete: (id: string) =>
    apiClient.delete<ApiResponse>(`/notes/${id}`),
}
