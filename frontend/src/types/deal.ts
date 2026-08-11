export interface Deal {
  id: string
  title: string
  value: number
  currency: string
  stageId: string
  stageName: string
  pipelineId: string
  pipelineName: string
  customerId?: string
  customerName?: string
  companyId?: string
  companyName?: string
  assignedToId: string
  assignedToName: string
  probability: number
  expectedCloseDate?: string
  closedAt?: string
  source?: string
  tags: string[]
  notes?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export interface PipelineStage {
  id: string
  name: string
  pipelineId: string
  order: number
  color: string
  probability: number
}

export interface Pipeline {
  id: string
  name: string
  description?: string
  stages: PipelineStage[]
  workspaceId: string
  isDefault: boolean
  createdAt: string
  updatedAt: string
}

export interface CreateDealRequest {
  title: string
  value: number
  currency?: string
  stageId: string
  pipelineId: string
  customerId?: string
  companyId?: string
  assignedToId?: string
  probability?: number
  expectedCloseDate?: string
  source?: string
  tags?: string[]
  notes?: string
}

export type UpdateDealRequest = Partial<CreateDealRequest>
