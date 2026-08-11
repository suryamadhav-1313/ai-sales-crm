import apiClient from './client'
import type { ApiResponse } from '@/types'

export const uploadsApi = {
  upload: (file: File, folder?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (folder) formData.append('folder', folder)
    return apiClient.post<ApiResponse<{ url: string; path: string }>>('/uploads', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  delete: (path: string) =>
    apiClient.delete<ApiResponse>('/uploads', { data: { path } }),
}
