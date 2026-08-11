export interface DashboardStats {
  totalRevenue: number
  revenueChange: number
  activeDeals: number
  dealsChange: number
  totalLeads: number
  leadsChange: number
  conversionRate: number
  conversionChange: number
  totalCustomers: number
  customersChange: number
}

export interface RevenueChartData {
  date: string
  revenue: number
  target: number
}

export interface PipelineChartData {
  stage: string
  count: number
  value: number
  color: string
}

export interface ActivityFeedData {
  today: ActivitySummary[]
  thisWeek: ActivitySummary[]
}

export interface ActivitySummary {
  id: string
  type: string
  description: string
  time: string
  user: string
}
