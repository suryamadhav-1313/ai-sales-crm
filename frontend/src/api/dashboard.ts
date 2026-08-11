import apiClient from './client'
import type { DashboardStats, RevenueChartData, PipelineChartData, ActivityFeedData, ApiResponse } from '@/types'

export const dashboardApi = {
  stats: () =>
    apiClient.get<ApiResponse<DashboardStats>>('/dashboard/stats'),

  revenueChart: (period?: '7d' | '30d' | '90d' | '1y') =>
    apiClient.get<ApiResponse<RevenueChartData[]>>(`/dashboard/revenue-chart?period=${period || '30d'}`),

  pipelineChart: () =>
    apiClient.get<ApiResponse<PipelineChartData[]>>('/dashboard/pipeline-chart'),

  activityFeed: () =>
    apiClient.get<ApiResponse<ActivityFeedData>>('/dashboard/activity-feed'),
}
