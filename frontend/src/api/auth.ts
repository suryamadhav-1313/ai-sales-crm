import apiClient from './client'
import type { LoginRequest, LoginResponse, RegisterRequest, User, UpdateProfileRequest, ApiResponse } from '@/types'

export const authApi = {
  login: (data: LoginRequest) =>
    apiClient.post<ApiResponse<LoginResponse>>('/auth/login', data),

  register: (data: RegisterRequest) =>
    apiClient.post<ApiResponse<LoginResponse>>('/auth/register', data),

  logout: () =>
    apiClient.post<ApiResponse>('/auth/logout'),

  me: () =>
    apiClient.get<ApiResponse<User>>('/auth/me'),

  forgotPassword: (email: string) =>
    apiClient.post<ApiResponse>('/auth/forgot-password', { email }),

  resetPassword: (data: { token: string; email: string; password: string; passwordConfirmation: string }) =>
    apiClient.post<ApiResponse>('/auth/reset-password', data),

  updateProfile: (data: UpdateProfileRequest) =>
    apiClient.put<ApiResponse<User>>('/auth/profile', data),

  updatePassword: (data: { currentPassword: string; password: string; passwordConfirmation: string }) =>
    apiClient.put<ApiResponse>('/auth/password', {
      currentPassword: data.currentPassword,
      newPassword: data.password,
    }),
}
