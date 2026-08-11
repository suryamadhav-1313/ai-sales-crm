import apiClient from './client'
import type { ApiResponse } from '@/types'

export const aiApi = {
  generateEmail: (data: { prompt: string; context?: { customerName?: string; companyName?: string } }) =>
    apiClient.post<ApiResponse<{ subject: string; body: string }>>('/ai/generate-email', data),

  suggestFollowUp: (data: { customerId?: string; dealId?: string }) =>
    apiClient.post<ApiResponse<{ suggestions: string[] }>>('/ai/follow-up-suggestions', data),

  scoreLead: (leadId: string) =>
    apiClient.post<ApiResponse<{ score: number; reasoning: string }>>(`/ai/score-lead/${leadId}`),

  summarizeNote: (noteId: string) =>
    apiClient.post<ApiResponse<{ summary: string }>>(`/ai/summarize-note/${noteId}`),
}
